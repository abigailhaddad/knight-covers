CFLAGS = -O3 -march=native -Wall

all: beam finish

beam: beam.c
	$(CC) $(CFLAGS) -o $@ $<

finish: finish.c
	$(CC) $(CFLAGS) -o $@ $< -lm

check: all
	python tests.py
	python verify.py
