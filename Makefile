CC := gcc

LIB_NAME := solver/solver_lib.so

CFLAGS := -pedantic -Wall -std=c23 -fPIC -g -O2
LDFLAGS := -shared

SRC := solver/solver.c
OBJ := $(SRC:.c=.o)

all: $(LIB_NAME)

$(LIB_NAME): $(OBJ)
	$(CC) $(LDFLAGS) -o $@ $^

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

simulate_wave: $(LIB_NAME)
	python3 run/simulate_wave.py

resonance_scan: $(LIB_NAME)
	python3 run/resonance_scan.py

clean:
	rm -f $(OBJ) $(LIB_NAME)

.PHONY: all clean simulate_wave resonance_scan