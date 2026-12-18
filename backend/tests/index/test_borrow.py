"""`borrow` without a database: a pool lends, a connection passes through."""


def test_borrow_lends_from_a_pool_and_passes_a_connection_through():
    from contextlib import contextmanager

    from navigator.index.db import borrow

    class Pool:
        lent = 0

        def getconn(self): ...

        @contextmanager
        def connection(self):
            Pool.lent += 1
            yield "pooled"

    conn = object()
    with borrow(conn) as got:
        assert got is conn
    with borrow(Pool()) as got:
        assert got == "pooled" and Pool.lent == 1
