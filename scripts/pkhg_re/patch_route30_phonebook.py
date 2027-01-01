"""Idempotent source transformation of the stock phone book contact 10.

Keep its permanent save index, trainer ID, map ID, local script, rematch
schedule, and gift. Only class/greeting and the two UI sort permutations
change. The expected stock file is verified before writing.
"""
import argparse
import hashlib
import struct
from pathlib import Path

STOCK_SHA = "0fa36c5ea00e02275dff2a95e66bf35b992f5fdaeb9355841f64a6b2cdce878f"
COUNT = 75
CONTACT = 10
ROW = 20
START = 4
PICNICKER = 5
GREETING = 7


def digest(data):
    return hashlib.sha256(data).hexdigest()


def idx(i, field):
    return START + i*ROW + field


def relocate_rank(data, field, old, new):
    assert sorted(data[idx(i,field)] for i in range(COUNT)) == list(range(1,COUNT+1))
    assert data[idx(CONTACT,field)] == old
    for i in range(COUNT):
        at = idx(i,field)
        rank = data[at]
        if i == CONTACT:
            data[at] = new
        elif new < old and new <= rank < old:
            data[at] += 1
        elif old < new and old < rank <= new:
            data[at] -= 1
    assert sorted(data[idx(i,field)] for i in range(COUNT)) == list(range(1,COUNT+1))


def apply(stock):
    assert len(stock)==START+COUNT*ROW and struct.unpack_from("<I",stock)[0]==COUNT
    assert digest(stock)==STOCK_SHA
    data=bytearray(stock)
    assert all(data[idx(i,0)]==i for i in range(COUNT))
    assert data[idx(CONTACT,3)]==2 and data[idx(CONTACT,12)]==0
    assert struct.unpack_from("<HHHH",data,idx(CONTACT,4))==(8,34,45,29)
    # Female Picnicker greeting profile corroborated by Liz and Tiffany.
    assert all(data[idx(i,3)]==PICNICKER and data[idx(i,12)]==GREETING
               for i in (12,54))
    data[idx(CONTACT,3)]=PICNICKER
    data[idx(CONTACT,12)]=GREETING
    # Title sorted Picnicker Erin / Gina / Liz / Nora / Tiffany.
    # Name sorted Mother / Nora / Parry. Moving 40->55 shifts old
    # 41..55 down, preserving every other relative order.
    assert data[idx(12,16)]==53 and data[idx(54,16)]==54
    assert data[idx(0,17)]==55 and data[idx(45,17)]==56
    relocate_rank(data,16,75,54)
    relocate_rank(data,17,40,55)
    return bytes(data)


def reverse(data):
    old=bytearray(data)
    assert old[idx(CONTACT,3)]==PICNICKER and old[idx(CONTACT,12)]==GREETING
    old[idx(CONTACT,3)]=2
    old[idx(CONTACT,12)]=0
    relocate_rank(old,16,54,75)
    relocate_rank(old,17,55,40)
    return bytes(old)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("book",type=Path)
    a=p.parse_args()
    old=a.book.read_bytes()
    if digest(old)==STOCK_SHA:
        a.book.write_bytes(apply(old))
    else:
        assert apply(reverse(old))==old, "unexpected phone book revision"
    print("Route30 contact 10 Nora: class, greeting and sort ranks verified")


if __name__=="__main__":
    main()
