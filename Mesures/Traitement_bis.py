import matplotlib.pyplot as plt
import numpy as np
import os

dossier = "C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Mesures\\Tendon"
i = 0
fig, ax = plt.subplots(len(os.listdir(dossier)), 2,
                       figsize=(7, 15), layout="constrained")

for fichier in sorted(os.listdir(dossier), key=lambda i: int(i.split(".")[0])):
    data = np.genfromtxt(os.path.join(dossier, fichier),
                         delimiter=",", skip_header=7, usecols=(0, 1, 3))
    temps = data[:, 0]
    force = data[:, 1]
    elongation_absolue = data[:, 2]
    ax[i, 0].plot(temps, force, label=fichier)
    ax[i, 1].plot(temps, elongation_absolue)
    ax[i, 0].legend()
    i += 1

plt.savefig(
    "C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Mesures\\output.pdf")
