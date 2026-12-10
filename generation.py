import random
import numpy as np
from cli import args

# Opcodes of all instructions
OPCODES = dict(LUI='0110111', AUIPC='0010111', JAL='1101111', JALR='1100111', BEQ='1100011', BNE='1100011',
               BLT='1100011', BGE='1100011', BLTU='1100011', BGEU='1100011', LB='0000011', LH='0000011', LW='0000011',
               LBU='0000011', LHU='0000011', SB='0100011', SH='0100011', SW='0100011', ADDI='0010011', SLTI='0010011',
               SLTIU='0010011', XORI='0010011', ORI='0010011', ANDI='0010011', SLLI='0010011', SRLI='0010011',
               SRAI='0010011', ADD='0110011', SUB='0110011', SLL='0110011', SLT='0110011', SLTU='0110011',
               XOR='0110011', SRL='0110011', SRA='0110011', OR='0110011', AND='0110011', MUL='0110011', MULH='0110011',
               MULHSU='0110011', MULHU='0110011', DIV='0110011', DIVU='0110011', REM='0110011', REMU='0110011')

# Function codes of all instructions that need one
FUNCT_CODES = dict(JALR='000', BEQ='000', BNE='001', BLT='100', BGE='101', BLTU='110', BGEU='111', LB='000', LH='001',
                   LW='010', LBU='100', LHU='101', SB='000', SH='001', SW='010', ADDI='000', SLTI='010', SLTIU='011',
                   XORI='100', ORI='110', ANDI='111', SLLI='001', SRLI='101', SRAI='101', ADD='000', SUB='000',
                   SLL='001', SLT='010', SLTU='011', XOR='100', SRL='101', SRA='101', OR='110', AND='111', MUL='000',
                   MULH='001', MULHSU='010', MULHU='011', DIV='100', DIVU='101', REM='110', REMU='111')

STORED_MEMORY_LOCATIONS = []

REGISTERS_TO_USE = []

SHIFT_IMMEDIATE_INSTRUCTION_NAMES = {'SLLI', 'SRLI', 'SRAI'}

M_EXTENSION_NAMES = {'MUL', 'MULH', 'MULHSU', 'MULHU', 'DIV', 'DIVU', 'REM', 'REMU'}

LOAD_INSTRUCTION_NAMES = {'LB', 'LH', 'LW', 'LBU', 'LHU'}

Instructions_Number = int(args.instructions, 0)

# Converting a 32 bit binary string instruction to a hexadecimal one
def convert_to_hex(binary_instruction):
    # return hex(int(binary_instruction[::-1], 2))[2:]
    return format(int(binary_instruction, 2), '08x')

Instructions_list_binary = []
instructions_list_assembly = []
instructions_list_hex = []

# Appending Instruction in corresponding lists
def add_instructions(binary, assembly, hex):
    Instructions_list_binary.append(binary)
    instructions_list_assembly.append(assembly)
    instructions_list_hex.append(hex)

# Function to generate an R-Type instruction
def generate_r(name, INSTRUCTION_CURRENT):
    # print('Generating R')
    opcode_instruction = OPCODES[name]
    func_instruction = FUNCT_CODES[name]

    # Choosing func7 code
    if name == 'SUB' or name == 'SRA':
        func7_instruction = '0100000'
    elif name in M_EXTENSION_NAMES:
        func7_instruction = '0000001'
    else:
        func7_instruction = '0000000'

    rs1_decimal = random.choice(REGISTERS_TO_USE)
    rs1_binary = "{0:05b}".format(rs1_decimal)
    rs2_decimal = random.choice(REGISTERS_TO_USE)
    rs2_binary = "{0:05b}".format(rs2_decimal)
    rd_decimal = random.choice(REGISTERS_TO_USE)
    rd_binary = "{0:05b}".format(rd_decimal)

    instruction_binary = func7_instruction + rs2_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
    instruction_assembly = format(name, '10s') + "x" + str(rd_decimal) + ", x" + str(rs1_decimal) + ", x" + str(
        rs2_decimal)

    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))

def generate_r_nonrandom(name, rs1, rs2, rd):
    # print('Generating non random R')
    opcode_instruction = OPCODES[name]
    func_instruction = FUNCT_CODES[name]

    # Choosing func7 code
    if name == 'SUB' or name == 'SRA':
        func7_instruction = '0100000'
    elif name in M_EXTENSION_NAMES:
        func7_instruction = '0000001'
    else:
        func7_instruction = '0000000'

    rs1_decimal = rs1
    rs1_binary = "{0:05b}".format(rs1_decimal)
    rs2_decimal = rs2
    rs2_binary = "{0:05b}".format(rs2_decimal)
    rd_decimal = rd
    rd_binary = "{0:05b}".format(rd_decimal)

    instruction_binary = func7_instruction + rs2_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
    instruction_assembly = format(name, '10s') + "x" + str(rd_decimal) + ", x" + str(rs1_decimal) + ", x" + str(
        rs2_decimal)

    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))


# Function to generate an I-Type instruction
def generate_i(name, INSTRUCTION_CURRENT):
    # print('Generating I')
    opcode_instruction = OPCODES[name]
    func_instruction = FUNCT_CODES[name]
    rs1_decimal = random.choice(REGISTERS_TO_USE)
    rs1_binary = "{0:05b}".format(rs1_decimal)
    rd_decimal = random.choice(REGISTERS_TO_USE)
    rd_binary = "{0:05b}".format(rd_decimal)

    # Special cases for shift and load instructions
    if name in SHIFT_IMMEDIATE_INSTRUCTION_NAMES:
        if name == 'SRAI':
            imm = '0100000'
        else:
            imm = '0000000'

        shamt_decimal = np.random.randint(0, 32)
        shamt_binary = "{0:05b}".format(shamt_decimal)
        instruction_binary = imm + shamt_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
        instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", x" + str(rs1_decimal) + ", " + str(
            shamt_decimal)
    elif name in LOAD_INSTRUCTION_NAMES:
        rs1_decimal = int(args.memreg) if args.memreg else 2
        rs1_binary = "{0:05b}".format(rs1_decimal)
        if(not args.nomem):
            #Storing is allowed
            if(not STORED_MEMORY_LOCATIONS):
                global Instructions_Number
                Instructions_Number += 1
                generate_s('SW')
            imm_decimal = random.choice(STORED_MEMORY_LOCATIONS)  # Choose from stored in locations
        else:
            #Storing is not allowed
            imm_decimal = 1
            while(imm_decimal % 4):
                imm_decimal = np.random.randint(0, 2048)
        
        imm_binary = "{0:012b}".format(imm_decimal)
        instruction_binary = imm_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
        instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", " + str(imm_decimal) + "(x" \
            + str(rs1_decimal) + ")"
    else:
        imm_decimal = np.random.randint(0, 2048)
        imm_binary = "{0:012b}".format(imm_decimal)
        instruction_binary = imm_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
        instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", x" + str(rs1_decimal) + ", " + str(
            imm_decimal)

    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))

def generate_i_nonrandom(name, rs1_decimal, rd_decimal, imm_decimal, edit = False, index = 0):
    opcode_instruction = OPCODES[name]
    func_instruction = FUNCT_CODES[name]
    rs1_binary = "{0:05b}".format(rs1_decimal)
    rd_binary = "{0:05b}".format(rd_decimal)

    # Special cases for shift and load instructions
    if name in SHIFT_IMMEDIATE_INSTRUCTION_NAMES:
        if name == 'SRAI':
            imm = '0100000'
        else:
            imm = '0000000'

        shamt_decimal = imm_decimal
        shamt_binary = "{0:05b}".format(shamt_decimal)
        instruction_binary = imm + shamt_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
        instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", x" + str(rs1_decimal) + ", " + str(
            shamt_decimal)
    elif name in LOAD_INSTRUCTION_NAMES:
        rs1_decimal = 0
        rs1_binary = "{0:05b}".format(rs1_decimal)
        imm_binary = "{0:012b}".format(imm_decimal)
        instruction_binary = imm_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
        instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", " + str(imm_decimal) + "(x" \
            + str(rs1_decimal) + ")"
    else:
        imm_binary = "{0:012b}".format(imm_decimal)
        instruction_binary = imm_binary + rs1_binary + func_instruction + rd_binary + opcode_instruction
        instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", x" + str(rs1_decimal) + ", " + str(
            imm_decimal)
    if(not edit):
        add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))
    else:
        instructions_list_assembly[index] = instruction_binary
        instructions_list_assembly[index] = instruction_assembly
        instructions_list_hex[index] = convert_to_hex(instruction_binary)


# Function to generate an S-Type instruction
def generate_s(name, INSTRUCTION_CURRENT):
    opcode_instruction = OPCODES[name]
    func_instruction = FUNCT_CODES[name]
    rs1_decimal = int(args.memreg,0)
    rs1_binary = "{0:05b}".format(rs1_decimal)
    rs2_decimal = random.choice(REGISTERS_TO_USE)
    rs2_binary = "{0:05b}".format(rs2_decimal)
    imm_decimal = 1
    while(imm_decimal % 4):
        imm_decimal = np.random.randint(0, 2048) 
    imm_binary = "{0:012b}".format(imm_decimal)

    # Add address to locations to load from list
    STORED_MEMORY_LOCATIONS.append(imm_decimal)

    instruction_binary = imm_binary[0:7] + rs2_binary + rs1_binary + func_instruction + imm_binary[
                                                                                         7:] + opcode_instruction
    instruction_assembly = format(name, '10s') + "\tx" + str(rs2_decimal) + ", " + str(imm_decimal) + "(x" \
        + str(rs1_decimal) + ")"
    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))


# Function to generate an SB-Type instruction
def generate_sb(name, INSTRUCTION_CURRENT):
    # print('Generating SB')
    opcode_instruction = OPCODES[name]
    func_instruction = FUNCT_CODES[name]
    rs1_decimal = random.choice(REGISTERS_TO_USE)
    rs1_binary = "{0:05b}".format(rs1_decimal)
    rs2_decimal = random.choice(REGISTERS_TO_USE)
    rs2_binary = "{0:05b}".format(rs2_decimal)

    imm_decimal = np.random.randint(4, 100)

    # If immediate address is current one, regenerate another.
    while imm_decimal % 4:
        imm_decimal = np.random.randint(4, 100)

    if(args.debug):
        print(f"Jumping ahead by: {imm_decimal}")

    imm_binary = "{0:012b}".format(imm_decimal)
    instruction_binary = imm_binary[0] + imm_binary[2:8] + rs2_binary + rs1_binary + func_instruction + \
        imm_binary[8:] + imm_binary[1] + opcode_instruction
    instruction_assembly = format(name, '10s') + "\tx" + str(rs1_decimal) + ", x" + str(rs2_decimal) + ", .+" + str(
        imm_decimal)
    
    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))

    global Instructions_Number
    
    for i in range(imm_decimal//4):
        # Insert random ops
        Instructions_Number += 1
        if(args.debug):
            print("random/nop")
        instruction_name = random.choice(list({'ADDI', 'SLTI', 'SLTIU', 'XORI', 'ORI', 'ANDI', 'SLLI', 'SRLI','SRAI', 'LB', 'LH', 'LW', 'LBU', 'LHU'}))
        if(args.i):
            generate_i(instruction_name, 0)
        else:
            #Insert NOP if I type instructions are not available
            generate_r_nonrandom('ADD', 0, 0, 0)

# Function to generate a U-Type instruction
def generate_u(name, INSTRUCTION_CURRENT):
    # print('Generating U')
    opcode_instruction = OPCODES[name]
    rd_decimal = random.choice(REGISTERS_TO_USE)
    rd_binary = "{0:05b}".format(rd_decimal)
    imm_decimal = np.random.randint(0, 1048575)
    imm_binary = "{0:020b}".format(imm_decimal)

    instruction_binary = imm_binary + rd_binary + opcode_instruction
    instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", " + str(imm_decimal)

    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))


# Function to generate an UJ-Type instruction
def generate_uj(name, INSTRUCTION_CURRENT):
    # print('Generating UJ')
    opcode_instruction = OPCODES[name]
    rd_decimal = random.choice(REGISTERS_TO_USE)
    rd_binary = "{0:05b}".format(rd_decimal)

    imm_decimal = np.random.randint(4, 100)
    
    # If immediate address is current one, regenerate another.
    while imm_decimal % 4:
        imm_decimal = np.random.randint(4, 100)

    imm_binary = "{0:020b}".format(imm_decimal)

    instruction_binary = imm_binary[0] + imm_binary[10:] + imm_binary[9] + imm_binary[1:9] + rd_binary + opcode_instruction
    instruction_assembly = format(name, '10s') + "\tx" + str(rd_decimal) + ", .+" + str(imm_decimal)

    add_instructions(instruction_binary, instruction_assembly, convert_to_hex(instruction_binary))
    
    global Instructions_Number
    
    for i in range(imm_decimal//4):
        # Insert random ops
        Instructions_Number += 1
        if(args.debug):
            print("random/nop")
        instruction_name = random.choice(list({'ADDI', 'SLTI', 'SLTIU', 'XORI', 'ORI', 'ANDI', 'SLLI', 'SRLI','SRAI', 'LB', 'LH', 'LW', 'LBU', 'LHU'}))
        if(args.i):
            generate_i(instruction_name, 0)
        else:
            #Insert NOP if I type instructions are not available
            generate_r_nonrandom('ADD', 0, 0, 0)