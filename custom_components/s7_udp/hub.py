"""UDP protokol PLC <-> HA (bez zavislosti na Home Assistantu)."""
import asyncio
import logging
import struct
import time

_LOGGER = logging.getLogger(__name__)

MAGIC = 0xA5
STATE, CMD, ACK, QUERY = 1, 2, 3, 4
NBITS = 128
NB = NBITS // 8
RX = struct.Struct(">BBBB%ds" % NB)         # magic, typ, seq, potvrzeny povel, stavy
TX = struct.Struct(">BBBB%ds%ds" % (NB, NB))  # magic, typ, seq, 0, set, reset


class S7Hub(asyncio.DatagramProtocol):
    def __init__(self, host, port, timeout=150.0, retry=0.3, tries=4):
        self.host, self.port = host, port
        self.timeout, self.retry, self.tries = timeout, retry, tries
        self.states = 0
        self.available = False
        self._transport = None
        self._listeners = []
        self._last_rx = 0.0
        self._seq = 0
        self._set = 0
        self._reset = 0
        self._wake = asyncio.Event()
        self._acked = asyncio.Event()
        self._tasks = []

    async def start(self, listen_port):
        loop = asyncio.get_running_loop()
        await loop.create_datagram_endpoint(
            lambda: self, local_addr=("0.0.0.0", listen_port))
        self._tasks = [loop.create_task(self._sender()),
                       loop.create_task(self._watchdog())]

    async def async_stop(self):
        for task in self._tasks:
            task.cancel()
        if self._transport:
            self._closed = asyncio.get_running_loop().create_future()
            self._transport.close()
            await self._closed

    def stop(self):
        for task in self._tasks:
            task.cancel()
        if self._transport:
            self._transport.close()

    def connection_lost(self, exc):
        closed = getattr(self, "_closed", None)
        if closed and not closed.done():
            closed.set_result(None)

    def add_listener(self, callback):
        self._listeners.append(callback)
        return lambda: self._listeners.remove(callback)

    def _notify(self):
        for callback in list(self._listeners):
            callback()

    def _send(self, kind, seq=0, set_mask=0, reset_mask=0):
        if self._transport:
            self._transport.sendto(
                TX.pack(MAGIC, kind, seq, 0,
                        set_mask.to_bytes(NB, "little"),
                        reset_mask.to_bytes(NB, "little")),
                (self.host, self.port))

    def connection_made(self, transport):
        self._transport = transport

    def error_received(self, exc):
        _LOGGER.debug("UDP chyba: %s", exc)

    def datagram_received(self, data, addr):
        if addr[0] != self.host or len(data) != RX.size:
            _LOGGER.debug("zahozen paket od %s, %d B (ocekavam %s, %d B)",
                          addr[0], len(data), self.host, RX.size)
            return
        magic, kind, seq, cmd_ack, raw = RX.unpack(data)
        states = int.from_bytes(raw, "little")
        if magic != MAGIC or kind != STATE:
            return
        _LOGGER.debug("PLC -> HA seq=%d povel=%d stavy=%x", seq, cmd_ack, states)
        self._send(ACK, seq)
        self._last_rx = time.monotonic()
        if cmd_ack and cmd_ack == self._seq:
            self._acked.set()
        if states != self.states or not self.available:
            self.states, self.available = states, True
            self._notify()

    def get(self, bit):
        return bool(self.states >> bit & 1)

    def pulse(self, bit, seconds=0.3):
        self.command(bit, True)
        asyncio.get_running_loop().call_later(seconds, self.command, bit, False)

    def command(self, bit, on):
        """Zaradi povel; vic povelu najednou se slouci do jednoho paketu."""
        mask = 1 << bit
        if on:
            self._set |= mask
            self._reset &= ~mask
        else:
            self._reset |= mask
            self._set &= ~mask
        self._wake.set()

    async def _sender(self):
        while True:
            await self._wake.wait()
            self._wake.clear()
            set_mask, reset_mask = self._set, self._reset
            self._set = self._reset = 0
            if not (set_mask or reset_mask):
                continue
            self._seq = self._seq % 255 + 1
            self._acked.clear()
            for _ in range(self.tries):
                self._send(CMD, self._seq, set_mask, reset_mask)
                try:
                    await asyncio.wait_for(self._acked.wait(), self.retry)
                    break
                except asyncio.TimeoutError:
                    pass
            else:
                _LOGGER.warning("PLC %s nepotvrdilo povel", self.host)

    async def _watchdog(self):
        while True:
            silent = time.monotonic() - self._last_rx
            if self.available and self.timeout and silent > self.timeout:
                _LOGGER.debug("ticho %.0f s -> nedostupne", silent)
                self.available = False
                self._notify()
            # ticho: aktivne se zeptat PLC, dokud se neozve (davno pred timeoutem)
            if not self.available or (self.timeout and silent > self.timeout / 3):
                self._send(QUERY)
            await asyncio.sleep(5)
