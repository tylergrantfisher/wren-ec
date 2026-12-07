CUSTOM_MATRIX = lite
# EC matrix: analog reads through the 74HC4051 and the op-amp
ANALOG_DRIVER_REQUIRED = yes
SRC += ec_logic.c ec_matrix.c
