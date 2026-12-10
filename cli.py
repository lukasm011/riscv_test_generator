import argparse

#CL Argument parsing
parser = argparse.ArgumentParser(description="test generator parser")
parser.add_argument('-r', action="store_true") #r type
parser.add_argument('-i', action="store_true") #i type
parser.add_argument('-s', action="store_true") #s type
parser.add_argument('-b', action="store_true") #sb type
parser.add_argument('-u', action="store_true") #u type
parser.add_argument('-j', action="store_true") #uj type
parser.add_argument('-m', action="store_true") #m_ext type
parser.add_argument('-reset', action="store_true") #inserts reset sequence at program start
parser.add_argument('-debug', action="store_true") #enable debug output
parser.add_argument('-nomem', action="store_true") #bypasses store before load requirement
parser.add_argument('-memreg', action="store", dest='memreg', default = "2") #sets the register the base mem address is kept in, defaults to 2
parser.add_argument('-cases', action="store", dest='cases', default = "1") #sets the number of test programs to create
parser.add_argument('-instructions', action="store", dest='instructions', default="1") #sets the number of instructions per program
parser.add_argument('-regs', action="store", dest='regs', default = "1") #sets the number of registers to be used in each program
parser.add_argument('-progstart', action="store", dest='progstart', default="0x4000") #sets the address at which the program code starts, defaults to 0x4000
args = parser.parse_args()