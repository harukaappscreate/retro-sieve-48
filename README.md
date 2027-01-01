# RETRO SIEVE 48 (rev 0.1)

**The numbers from 1 to 225 in a spiral, with a blue lamp for each. Six of the numbers have a switch. Slide it, and all multiples of that number go dark. What is left are the primes. No processor, no program.**

![A yellow circuit board that looks like a page of a writing pad. Numbers written by hand in a spiral. Blue lamps are lit at the primes only](images/board.jpg)

Slide 2, 3, 5, 7, 11 and 13, in any order. 48 lamps stay lit, and they line up on diagonals.

### ▶ [Press the numbers in the browser](https://harukaappscreate.github.io/retro-sieve-48/)

[![All lamps are lit. 2 is pressed, and every second lamp goes dark, then the multiples of 3, 5, 7, 11, 13. 48 lamps are left. Red lines join them along the diagonals. Then the back of the board, with diodes like notes on lines of music](images/sieve.gif)](https://harukaappscreate.github.io/retro-sieve-48/)

*All pictures are 3D drawings, not photos. What you see on the board comes from the files for the factory. On the page the lamps go dark one after the other, so that the eye can follow. On a real board it would happen at once.*

An entry for **Retro Board Jam 2026** (fabPlane) by haruka_apps.

> **This is an unofficial project by one person, not affiliated with fabPlane or any maker of the parts.**
> **Nothing of it has been manufactured or tested yet.** Use at your own risk. No warranty.

## Why retro

Around 240 BC Eratosthenes found the primes with a sieve: take a number, cross out all its multiples, take the next one that is left. What is never crossed out is a prime.

In 1963 the mathematician Stanisław Ulam sat in [a long and boring talk](https://mathshistory.st-andrews.ac.uk/Extras/Ulam_spiral) and wrote the numbers in a spiral. When he marked the primes, they [lined up on diagonals](https://www.sciencenews.org/?p=25805). In March 1964 his spiral was on the cover of Scientific American.

So this board is a yellow writing pad with a doodle on it, and the doodle can do the sieving. (The pad is my picture of it. I do not know what paper he had.)

## How it works

![The lamp of number 15. Its current comes through a resistor. One diode goes to the line of 3, one to the line of 5. The switch of 3 is closed, so the current goes through the diode and the lamp is dark](images/how.png)

- Every lamp gets its own current from 5 V through a resistor of 2.2k.
- **A diode does the crossing out.** From each lamp, one diode goes to the line of each of its prime factors. 15 has two: one to the line of 3, one to the line of 5.
- A switch connects its line to GND. Now the current of all those lamps goes through the diodes. That holds them at about 0.7 volts, and a blue lamp needs more than 2.
- The lamp of a prime has no diode, so no switch can put it out.
- **Six switches are enough.** A number that is not a prime has a factor that is not larger than its square root. The root of 225 is 15, and the primes up to 15 are 2, 3, 5, 7, 11 and 13.
- The order makes no difference. The diodes do not know it.

**1 is not a prime.** A prime has two divisors, and 1 has only one. No switch would ever put it out, so its square has no lamp, only a golden dot and a note.

![Close up: slide switches in the squares of 2, 3, 5, 7 and 11. The lamps of the primes are lit](images/keys.jpg)

## The back is music

![Close up of the back: rows of six lines, like music. Small black diodes lie on them like notes](images/score.jpg)

Each number is a bar, and each diode is a note. The six lines are 2, 3, 5, 7, 11 and 13, and they are real: copper, with the cathode of every diode on it. 30 = 2 x 3 x 5 is a chord of three notes.

**A bar without a note is a prime.** (1 is silent too, and it says *no lamp* there.) The board has no sound. But [the page](https://harukaappscreate.github.io/retro-sieve-48/) can play it, and then the primes are the silences.

## The circuit

- 224 blue LEDs, 224 resistors, 295 diodes, 6 slide switches, and the USB-C socket with a fuse. That is all.
- **111 diodes** are on the line of 2, 74 on 3, 44 on 5, 31 on 7, 19 on 11 and 16 on 13.
- A lit lamp gets 1.07 mA. A dark one takes almost 2 mA, because its diode leaves more voltage at the resistor. So the board takes 240 mA with all lamps lit, and 399 mA when only the primes are left.
- The switch of 2 carries up to 214 mA. It has two contacts side by side, each made for 300 mA.

[Schematic as PDF](hardware/retro-sieve-48-schematic.pdf), one page for each row of the spiral.

## The board

| Front | Back |
|---|---|
| ![Front, as in the files for the factory](images/front.jpg) | ![Back: 15 rows of six lines, like music](images/back.jpg) |

200 x 238 mm, 1.6 mm, 2 layers, **yellow** solder mask, **black** silkscreen, ENIG (gold).

The ruled lines of the paper run over the 5 V rails, one for each row. All wires follow a rule, so they come from a short script and not from a router.

| Part | What it does |
|---|---|
| 224 x Lite-On LTST-C171TBKT, blue, 0805 | The lamps |
| 224 x 2.2k, 0402 | One for each lamp, behind it |
| 295 x 1N4148WT, SOD-523 | One for each prime factor |
| 6 x C&K JS202011JCQN | The switches |
| GCT USB4105-GF-A, fuse, protection diode, two capacitors | 5 V from USB-C |

All with a shop and a link in the [parts list](hardware/manufacturing/retro-sieve-48_bom.csv).

## Building one

Nobody has built it yet, so take this as the plan.

1. **Order the board with assembly:** `hardware/manufacturing/retro-sieve-48_gerbers.zip`, yellow, black print, ENIG, 1.6 mm. Parts in `..._bom.csv`, places in `..._positions.csv`. There are 756 parts to solder, lamps and switches in front, everything else behind.
   `WayWayWay` is printed on the back. PCBWay puts the order number there if you choose "Specify a location".
2. **Ask the factory to check the direction** of two parts: the lamps have the cathode on the left, seen from the front. The diodes have it on the line.
3. **Take all lamps from one reel,** so that they look alike.
4. **First test:** plug in USB-C and measure at the two test points behind, 5 V and GND. All 224 lamps should be lit.
5. Then slide one switch after the other. Which side is "on" is not printed: I could not confirm it for this switch. Nothing breaks if you guess wrong.

It needs a USB-C charger or port that gives 0.5 A.

## What has been checked, and what has not

| | |
|---|---|
| Schematic and board in KiCad 10.0.9, and the board in KiCad 7.0.11 | 0 errors, 0 warnings, 0 unconnected ([1](hardware/checks/ERC.rpt), [2](hardware/checks/DRC.rpt)) |
| Schematic against the plan | 762 parts and 1553 pins, no difference |
| [The finished board file](hardware/checks/board.txt), read again | The copper of every net is one piece. Each switch reaches exactly the multiples of its number. 48 lamps have no way to a switch, and these are the 48 primes up to 225 |
| [The circuit in ngspice](hardware/checks/spice.txt), all 64 ways to set the switches | In each one exactly the right lamps are lit. Also with lamps that need 0.3 V less, diodes that need 0.2 V more and worse contacts |
| 4.6 V from a weak charger, and lamps that need 0.5 V more | They still get 0.68 mA |
| The page, in Chrome, on a computer and in the size of a phone | Pressing numbers on the board, all buttons and views work, no errors. It calculates the currents by itself and agrees with ngspice |
| **The board: how bright the lamps are, how the switches feel** | **not made, not tested** |
| The model of the lamp in the calculation | From the 3.3 V at 20 mA in the data sheet, and 2.67 V at 1 mA, which is my estimate |

About 1 mA is not much for a lamp. In a normal room you should see it well, in the sun hardly.

## Is it new?

The sieve and the spiral are not, and neither are diodes that put out a lamp. People have made primes light up before: [a sieve of Eratosthenes on an LED matrix](https://hackaday.com/2013/10/10/arduino-based-sieve-of-eratosthenes) with an Arduino, and [a prime number generator with an ATtiny2313](https://hackaday.com/2010/08/24/attiny2313-prime-number-generator). Both calculate the primes with a program.

When I searched on 2027-01-01, in a short search, I found no board where the sieve is only wires, diodes and switches, and none that has the spiral with a switch at the numbers. I may have missed one.

All of it was made during the jam. The circuit for USB-C comes from my earlier boards.

## Files

| Folder | |
|---|---|
| [hardware](hardware) | KiCad project, [schematic as PDF](hardware/retro-sieve-48-schematic.pdf), `manufacturing/` with Gerbers, parts list and positions, [checks](hardware/checks), and the [scripts](hardware/tools) that made it |
| [page](page) | The page, its source and how to build it |
| [docs](docs) | The finished page |

## How AI was used

Two models of Claude (Anthropic) worked on this. I asked for ideas, chose this one, and accepted the name.

- **Claude Fable 5.2** gave the idea: the spiral of Ulam, where diodes take the light away from the multiples.
- **Claude Opus 5.6** did the rest: the circuit and its calculation, the look, the scripts for the schematic, the board and the Gerber files, the checks, and the page.

What changed on the way, and what decided it:

- The first plan had six push buttons, 17 mm high, on a flat page. Slide switches are lower, and you can see which ones are on.
- The diodes should show the factors. Drawn on six lines they looked like music, and only then it became clear that the silent bars are the primes. But 1 was silent as well, so its bar got two words.
- A dark lamp takes more current than a lit one. That decided the resistors: with 2.2k the whole board stays below the 0.5 A of a simple USB port.

## License

MIT (c) 2027 haruka_apps. Parts by others: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The names of parts and companies belong to their owners. They are used here only to say what is meant.
