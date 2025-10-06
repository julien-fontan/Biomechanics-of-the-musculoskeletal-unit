import numpy as np
import matplotlib.pyplot as plt


afl = np.genfromtxt("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Mesures\\Muscle\\ActiveForceLength_default.csv",
                    delimiter=",", skip_header=1, usecols=(0, 1)).T
pfl = np.genfromtxt("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Mesures\\Muscle\\PassiveForceLength_default.csv",
                    delimiter=",", skip_header=1, usecols=(0, 1)).T
fv = np.genfromtxt("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Mesures\\Muscle\\ForceVelocity_default.csv",
                   delimiter=",", skip_header=1, usecols=(0, 1)).T


def nearest(array, x):
    # Extraire les abscisses (x) et les ordonnées (y) du tableau
    x_array = array[0]
    y_array = array[1]

    # Trouver l'indice de la valeur d'abscisse la plus proche
    idx = (np.abs(x_array - x)).argmin()

    # Retourner la valeur de l'ordonnée correspondante
    return y_array[idx]


def force(F_sortie, a, l_tot, v_tot, F0, l0_muscle, l0_ten, k, phi):
    l_t = (-F_sortie/k + l0_ten)/np.cos(phi)

    l_fib = (l_tot - l_t)/l0_muscle
    F_l = nearest(afl, l_fib)
    F_pe = nearest(pfl, l_fib)
    F_v = nearest(fv, v_tot)
    F = F0*(a*F_l*F_v+F_pe)
    return F


# éviter discontinuités
a > 0.01
fL(lm) > 0.1
