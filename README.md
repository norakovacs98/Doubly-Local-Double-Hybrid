# Doubly-Local-Double-Hybrid

so we have three directories:
Orbital generation
Training
and Evaluation

in the orbital generation we have the densities.py and teh local.py scripts, the denstities.py controns the pyscf like grid, PBe60, basis sets molecules etc and the local.py computes the exx and mp2 energy densities. It is written for UKS and also uses batches

in the training part:
we have a calc.py which runs the whole training and teh real scriptts for teh traning is in the opt directory.
in the opt you have all teh script to read in your data, to set up the neural network, to set up teh dft part of teh tranng and it aslo contains the testset data: slim20.py, slim16.py, W417.py and BH76_full.py
