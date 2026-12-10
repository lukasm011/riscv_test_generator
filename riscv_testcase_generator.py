#   ======================= A RISCV RANDOM TEST CASES GENERATOR ======================    #
#   Program takes as input number of test cases to produce, number of instructions, and   #
#   number of registers to use. Generates the instructions in binary, hex, and assembly.  #
#                           Authored by Amr Mohamed                                       #
#                           Edited by Lukas Mueller                                       #

import random
import numpy as np
import re
from cli import args 
import generation
from generation import LOAD_INSTRUCTION_NAMES

# Function to reverse a dictionary keys with values
def reverse_dict_with_iterable(dictionary):
    rev = {}
    for key, value in dictionary.items():
        for item in value:
            rev[item] = key
    return rev


# Instructions classified into types
TYPES_TO_INSTRUCTION = dict(U_TYPE={'LUI', 'AUIPC'}, UJ_TYPE={'JAL'},
                            SB_TYPE={'BEQ', 'BNE', 'BLT', 'BGE', 'BLTU', 'BGEU'},
                            I_TYPE={'ADDI', 'SLTI', 'SLTIU', 'XORI', 'ORI',
                                    'ANDI', 'SLLI', 'SRLI','SRAI', 'LB', 'LH', 'LW', 'LBU', 'LHU'}, #TODO: PULL L TYPE OUT AND MAKE THEM AN OWN SETTING
                                    S_TYPE={'SB', 'SH', 'SW'},
                            R_TYPE={'ADD', 'SUB', 'SLL', 'SLT', 'SLTU', 'XOR', 'SRL', 'SRA', 'OR', 'AND'},
                            M_EXT_TYPE={'MUL', 'MULH', 'MULHSU', 'MULHU', 'DIV', 'DIVU', 'REM', 'REMU'})

# Reversing the instructions table to correlate each instruction with its type directly
INSTRUCTION_TO_TYPE = reverse_dict_with_iterable(TYPES_TO_INSTRUCTION)

RESTRICTED_REGS = []

# Instruction generation wrapper
def generate_instruction(name, INSTRUCTION_CURRENT):
    if INSTRUCTION_TO_TYPE[name] == 'R_TYPE':
        generation.generate_r(name, INSTRUCTION_CURRENT)
    elif INSTRUCTION_TO_TYPE[name] == 'I_TYPE':
        generation.generate_i(name, INSTRUCTION_CURRENT)
    elif INSTRUCTION_TO_TYPE[name] == 'S_TYPE':
        generation.generate_s(name, INSTRUCTION_CURRENT)
    elif INSTRUCTION_TO_TYPE[name] == 'SB_TYPE':
        generation.generate_sb(name, INSTRUCTION_CURRENT)
    elif INSTRUCTION_TO_TYPE[name] == 'U_TYPE':
        generation.generate_u(name, INSTRUCTION_CURRENT)
    elif INSTRUCTION_TO_TYPE[name] == 'UJ_TYPE':
        generation.generate_uj(name, INSTRUCTION_CURRENT)

# Validaing Input
TEST_CASES_NUMBER = int(args.cases, 0)
while TEST_CASES_NUMBER < 1:
    TEST_CASES_NUMBER = input('Enter Number of test cases to produce: ')

for test_case in range(int(TEST_CASES_NUMBER)):
    # Initializing all variables
    REGISTERS_NUMBER = 0
    INSTRUCTION_CURRENT = 0

    # Get number of instructions to use
    while int(generation.Instructions_Number) < 1:
        generation.Instructions_Number = input('Enter Number of Instructions to produce(\033[91mnot including reset, if selected\033[0m): ')

    # Get number of registers to use
    REGISTERS_NUMBER = int(args.regs, 0)
    while int(REGISTERS_NUMBER) < 1 or int(REGISTERS_NUMBER) > 32:
        REGISTERS_NUMBER = input('Enter Number of Registers to use(1 to 32) : ')

    #insert reset sequence at start
    if(args.reset):
        generation.Instructions_Number += 31
        for i in range(1, 32):
            generation.generate_r_nonrandom('ADD', 0, 0, i)

    #insert register that keeps the first memory address
    RESTRICTED_REGS.append(int(args.memreg))
    
    #insert instructions to set up offset
    if(args.i or args.s):
        #Get first non-instruction address
        generation.Instructions_Number += 2 
        memfrom = generation.Instructions_Number * 4 + int(args.progstart, 0)
        
        #Find next power of two as lowest memory address for loadstores
        generation.generate_i_nonrandom('ADDI', 0, int(args.memreg), 1)
        generation.generate_i_nonrandom('SLLI', int(args.memreg), int(args.memreg), (memfrom-1).bit_length())
        setup_index = len(generation.instructions_list_assembly) - 1

    # Random Registers to use
    
    for i in range(int(REGISTERS_NUMBER)):
        reg = np.random.randint(1, 32)
        while reg in RESTRICTED_REGS:
            reg = np.random.randint(1, 32)
        generation.REGISTERS_TO_USE.append(reg)
    
    if(not(args.r or args.i or args.s or args.u or args.j or args.b or args.m)):
        print("INFO: No flags set, inferring all instructions are valid.")
    # Generating instructions
    for instruction in range(int(args.instructions, 0)):
        INSTRUCTION_CURRENT = instruction
        valid = False
        while(not valid):
            instruction_type = random.choice(list(TYPES_TO_INSTRUCTION.keys()))
            if(not(args.r or args.i or args.s or args.u or args.j or args.b or args.m)):
                valid = True
            match instruction_type:
                case "R_TYPE":
                    if(args.r):
                        valid = True
                case "I_TYPE":
                    if(args.i):
                        valid = True
                case "S_TYPE":
                    if(args.s):
                        valid = True
                case "SB_TYPE":
                    if(args.b):
                        valid = True
                case "U_TYPE":
                    if(args.u):
                        valid = True
                case "UJ_TYPE":
                    if(args.j):
                        valid = True
                case "M_EXT_TYPE":
                    if(args.m):
                        valid = True
        
        instruction_name = random.choice(list(TYPES_TO_INSTRUCTION.get(instruction_type)))
        if(args.debug):
            print(f"Got instruction {instruction_name} of type {instruction_type}")
        # Check for load instruction with no prior store
        if(not args.nomem):
            while instruction_name in LOAD_INSTRUCTION_NAMES and len(generation.STORED_MEMORY_LOCATIONS) == 0:
                instruction_name = random.choice(list(INSTRUCTION_TO_TYPE.keys()))
        generate_instruction(instruction_name, INSTRUCTION_CURRENT)
        if(args.debug):
            print(f"Generated instruction no {instruction}")

    if(args.i or args.s):
        memfrom = generation.Instructions_Number * 4 + int(args.progstart, 0)
        generation.generate_i_nonrandom('SLLI', int(args.memreg), int(args.memreg), (memfrom-1).bit_length(), edit = True, index = setup_index) #edit setup to set proper data memory base

    # Writing and formatting ouput files
    OUT_DIR = "/home/lukas/digital/onechipbook/sim/test_sw/build/"
    binary_file = open(OUT_DIR + "binary" + str(test_case + 1) + ".txt", "w")
    assembly_file = open(OUT_DIR + "assembly" + str(test_case + 1) + ".s", "w")
    hex_file = open(OUT_DIR + "hex" + str(test_case + 1) + ".v", "w")



    assembly_file.write('#test' + str(test_case + 1) + '.elf:     file format elf32-littleriscv\n\n\n')
    #assembly_file.write('Disassembly of section .text:\n\n00000000 <main>:\n')
    #hex_file.write("@00000000\n")

    if(args.debug):
        for instr in generation.instructions_list_assembly:
            print(instr)
        print(f"Size {len(generation.Instructions_list_binary)}")
        print(f"generation.Instructions_Number {generation.Instructions_Number}")

    for i in range(generation.Instructions_Number):
        binary_file.write(generation.Instructions_list_binary[i] + "\n")
        assembly_file.write(
            str(generation.instructions_list_assembly[i] + "\n"))
        split_hex = re.findall('..', generation.instructions_list_hex[i])
        if i % 4 == 0 and i != 0:
            hex_file.write("\n")
        hex_file.write(split_hex[3] + ' ' + split_hex[2] + ' ' + split_hex[1] + ' ' + split_hex[0] + ' ')
        if(args.debug):
            print(f"managed {i}")
    binary_file.close()
    assembly_file.close()
    hex_file.close()

    if(args.i or args.s):
        print(f"Memsize: {( 1 << (memfrom-1).bit_length() ) - 0x4000 + 2048}")
