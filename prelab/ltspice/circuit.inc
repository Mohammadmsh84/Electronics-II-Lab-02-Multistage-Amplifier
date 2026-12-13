* Figure 8, Lab 2 -- common circuit
VCC vcc 0 10
V1 src 0 SINE(0 {Ain} {F0}) AC {ACin}
RS src rs 50
C1 rs bb 100u
VSENSE bb b1 0
R1 vcc bb 56k
R2 bb 0 4.7k
Q1 x1 b1 e1 Q2N3904LAB
RE1 e1 0 220
Q2 c2 b2 x1 Q2N3904LAB
R5 vcc b2 27k
R6 b2 0 10k
RC2 vcc c2 10k
C2 c2 b3 100u
R4 vcc b3 100k
R3 b3 0 27k
Q3 vcc b3 e3 Q2N3904LAB
RE3 e3 0 1.8k
Q4 out e3 e4 Q2N3904LAB
RE4 e4 0 820
RC4 vcc out 4.7k
.include models.lib
.temp 27
.param F0=1k
.options plotwinsize=0 reltol=1e-5 abstol=1e-12 vntol=1e-7
