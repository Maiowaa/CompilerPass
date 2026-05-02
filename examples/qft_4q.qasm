OPENQASM 2.0;
qreg q[4];

// QFT-like circuit with intentional redundancies for optimization

h q[0];
rz(pi/2) q[1];
cx q[1], q[0];
rz(-pi/4) q[0];
cx q[1], q[0];
rz(pi/4) q[0];

// Redundant self-inverse gates
h q[0];
h q[0];
x q[1];
x q[1];

h q[1];
rz(pi/2) q[2];
cx q[2], q[1];
rz(-pi/4) q[1];
cx q[2], q[1];
rz(pi/4) q[1];

// Rotation merging
rz(0.1) q[3];
rz(0.2) q[3];
rx(pi) q[2];
rx(pi) q[2];

// Commutation reorder + cancellation
cx q[0], q[1];
z q[0];
cx q[0], q[1];

h q[2];
rz(pi/2) q[3];
cx q[3], q[2];
rz(-pi/4) q[2];
cx q[3], q[2];
rz(pi/4) q[2];

h q[3];

// Peephole rewrites
h q[0];
rz(pi/4) q[0];
h q[0];

t q[1];
t q[1];
s q[1];
s q[1];
