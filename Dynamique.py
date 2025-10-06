import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
from scipy.signal import butter, filtfilt

a=12
dossier="C:\\Users\\juli1\\Bureau\\Vidéo\\traité\\"

# Paramètres du modèle dynamique

m2, m3, m4 = 2.685, 6.775, 46.08/2 # masses
J2, J3, J4 = 0.0393, 0.1221, 1.08234+2*0.01327 # moments inertie
l2, l3, l4 = 0.43, 0.42, 0.45   # longueurs des segments
r2, r3, r4 = (3/5)*l2, (3/5)*l3, (3/5)*l4   # coordonnées des centres d'inertie
l, h = 0.13, 0.06   # longueurs du pied
g = 9.81  # pesanteur


# Paramètres des modèles musculo-tendineux

# Raideur et longueur à vide des tendons
k1, l0_1=180E3, 0.27 # Achille
k4, l0_4=569E3, 0.09 # tendon patellaire + du quadriceps

# Coordonnées d'insertion et bras de levier des muscles
dA= 0.43 # insertion : muscles du mollet
d1=0.054  # bras de levier : cheville
dD=0.42 # insertion : quadriceps
d4=0.06   # bras de levier : genou


def butter_lowpass(cutoff, fs, order=5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return b, a

def lowpass_filter(data, cutoff, fs, order=5):
    b, a = butter_lowpass(cutoff, fs, order=order)
    y = filtfilt(b, a, data)
    return y

def interpoler(array):
    # Indices correspondant aux données à 80 Hz
    n_points = len(array)
    indices_original = np.arange(n_points)
    # Indices correspondant aux données interpolées à 240 Hz
    n_points_new = n_points * 3  # 240 Hz est 3 fois plus que 80 Hz
    indices_new = np.linspace(0, n_points - 1, n_points_new)
    interp_func = interp1d(indices_original, array, kind='linear')
    data_240Hz = interp_func(indices_new)
    return data_240Hz

info=data = np.genfromtxt(dossier+f"{a}_info.txt", delimiter=',')
positions = np.load(dossier+f"{a}_pos.npy")
angles = np.load(dossier+f"{a}_ang.npy")



# diff, indice_debut, longueur, reglage=int(info[0]), int(info[1]), int(info[2]), int(info[3])
# positions=positions[:,indice_debut:indice_debut+longueur,:]
# angles=angles[:,:,indice_debut:indice_debut+longueur]

diff, indice_debut, reglage=int(info[0]), int(info[1]), int(info[3])
positions=positions[:,indice_debut:,:]
angles=angles[:,:,indice_debut:]


longueur=len(angles[0,0])
sol=(-1)*np.genfromtxt(dossier+f"{a}.txt")
sol = lowpass_filter(sol, 20, 80)
sol=interpoler(sol)
sol=sol[indice_debut+diff+reglage:indice_debut+diff+longueur+reglage]

num_points = positions.shape[1]
# sol=np.zeros((num_points))
N21 = np.zeros(num_points)
N32 = np.zeros(num_points)
N43 = np.zeros(num_points)
X21 = np.zeros(num_points)
X32 = np.zeros(num_points)
X43 = np.zeros(num_points)
Y21 = np.zeros(num_points)
Y32 = np.zeros(num_points)
Y43 = np.zeros(num_points)


# Accélérations de quelques points (nécéssaire pour les TRD)
dt = 1/240  # pas de temps vidéo
acc_cheville = np.gradient(np.gradient(positions[1], dt, axis=0), dt, axis=0)
acc_genou = np.gradient(np.gradient(positions[2], dt, axis=0), dt, axis=0)
acc_hanche = np.gradient(np.gradient(positions[3], dt, axis=0), dt, axis=0)



# plt.plot(N21, label="hyperstat")
# plt.plot(-N32, label="hyperstat")
# plt.legend()


# 2ème résolution : en ignorant les équations du bout de chaîne
for i in range(num_points):

    # ISOSTAT
    A = np.array([[1, 0, 0, 0, 0, 0, 0, 0, 0],   # TMD1
                  [-1, -1, 0, -np.sin(angles[1,0, i])*r2, np.sin(angles[1, 0, i])*(l2-r2), 0, np.cos(angles[1, 0, i])*r2, np.cos(angles[1, 0, i])*(l2-r2), 0],  # TMD2
                  [0, -1, -1, 0, -np.sin(angles[2, 0, i])*r3, np.sin(angles[2, 0, i]) * (l3-r3), 0, np.cos(angles[2, 0, i])*r3, np.cos(angles[2, 0, i])*(l3-r3)],  # TMD3
                  [0, 0, 0, 1, 0, 0, 0, 0, 0],    # TRD1 /x
                  [0, 0, 0, 0, 0, 0, 1, 0, 0],   # TRD1 /y
                  [0, 0, 0, -1, -1, 0, 0, 0, 0],    # TRD2
                  [0, 0, 0, 0, 0, 0, -1, -1, 0],    # TRD2
                  [0, 0, 0, 0, -1, -1, 0, 0, 0],    # TRD3
                  [0, 0, 0, 0, 0, 0, 0, -1, -1]])    # TRD3

    B = np.array([[sol[i]*l+0*h],   # TMD1
                  [J2 * angles[1, 2, i]],    # TMD2
                  [J3 * angles[2, 2, i]],  # TMD3
                  [0],  # TRD1 /x (inutile)
                  [sol[i]],  # TRD1 /y
                  [m2 * (acc_cheville[i, 0] - r2 * (angles[1, 2, i] * np.sin(angles[1, 0, i]) + angles[1, 1, i]**2 * np.cos(angles[1, 0, i])))],   # TRD 2 /x
                  [m2 * (acc_cheville[i, 1] + r2 * (angles[1, 2, i] * np.cos(angles[1, 0, i]) - angles[1, 1, i]**2 * np.sin(angles[1, 0, i]))) + m2 * g],   # TRD 2 /y
                  [m3 * (acc_genou[i, 0] - r3 * (angles[2, 2, i] * np.sin(angles[2, 0, i]) + angles[2, 1, i]**2 * np.cos(angles[2, 0, i])))],  # TRD 3 /x
                  [m3 * (acc_genou[i, 1] + r3 * (angles[2, 2, i] * np.cos(angles[2, 0, i]) - angles[2, 1, i]**2 * np.sin(angles[2, 0, i]))) + m3 * g]])  # TRD 3 /y


    # SANS LA BALANCE
    # A = np.array([[-1, -1, 0, -np.sin(angles[1, 0, i])*r2, np.sin(angles[1, 0, i])*(l2-r2), 0, np.cos(angles[1, 0, i])*r2, np.cos(angles[1, 0, i])*(l2-r2), 0], # TMD 2
    #           [0, -1, -1, 0, -np.sin(angles[2, 0, i])*r3, np.sin(angles[2, 0, i])*(l3-r3), 0, np.cos(angles[2, 0, i])*r3, np.cos(angles[2, 0, i])*(l3-r3)], # TMD 3
    #           [0, 0, -1, 0, 0, -np.sin(angles[3, 0, i])*r4, 0, 0, np.sin(angles[3, 0, i])], # TMD 3
    #           [0, 0, 0, -1, -1, 0, 0, 0, 0],    # TRD 2 /x
    #           [0, 0, 0, 0, 0, 0, -1, -1, 0],    # TRD 2 /y
    #           [0, 0, 0, 0, -1, -1, 0, 0, 0],    # TRD 3 /x
    #           [0, 0, 0, 0, 0, 0, 0, -1, -1],    # TRD 3 /x
    #           [0, 0, 0, 0, 0, -1, 0, 0, 0], # TRD 4 /y
    #           [0, 0, 0, 0, 0, 0, 0, 0, -1]])    # TRD 4 /y

    # B = np.array([[J2*angles[1, 2, i]], # TMD 2
    #           [J3*angles[2, 2, i]], # TMD 3
    #           [J4*angles[3, 2, i]], # TMD 4 
    #           [m2 * (acc_cheville[i, 0] - r2 * (angles[1, 2, i] * np.sin(angles[1, 0, i]) + angles[1, 1, i]**2 * np.cos(angles[1, 0, i])))],   # TRD 2 /x
    #           [m2 * (acc_cheville[i, 1] + r2 * (angles[1, 2, i] * np.cos(angles[1, 0, i]) - angles[1, 1, i]**2 * np.sin(angles[1, 0, i]))) + m2 * g],   # TRD 2 /y
    #           [m3 * (acc_genou[i, 0] - r3 * (angles[2, 2, i] * np.sin(angles[2, 0, i]) + angles[2, 1, i]**2 * np.cos(angles[2, 0, i])))],  # TRD 3 /x
    #           [m3 * (acc_genou[i, 1] + r3 * (angles[2, 2, i] * np.cos(angles[2, 0, i]) - angles[2, 1, i]**2 * np.sin(angles[2, 0, i]))) + m3 * g],  # TRD 3 /y
    #           [m4 * (acc_hanche[i, 0] - r4 * (angles[3, 2, i] * np.sin(angles[3, 0, i]) + angles[3, 1, i]**2 * np.cos(angles[3, 0, i])))],  # TRD 4 /x
    #           [m4 * (acc_hanche[i, 1] + r4 * (angles[3, 2, i] * np.cos(angles[3, 0, i]) - angles[3, 1, i]**2 * np.sin(angles[3, 0, i]))) + m4 * g]])  # TRD 4 /y

    X = np.linalg.solve(A,B)

    N21[i], N32[i], N43[i] = X[0, 0], X[1, 0], X[2, 0]
    X21[i], X32[i], X43[i] = X[3, 0], X[4, 0], X[5, 0]
    Y21[i], Y32[i], Y43[i] = X[6, 0], X[7, 0], X[8, 0]

# # 1ère résolution : système hyperstatique (minimisation de la somme des carrés)
# for i in range(num_points):
#     # HYPERSTAT
#     A = np.array([[1, 0, 0, 0, 0, 0, 0, 0, 0],   # TMD1
#                   [-1, -1, 0, -np.sin(angles[1, 0, i])*r2, np.sin(angles[1, 0, i])*(l2-r2), 0, np.cos(angles[1, 0, i])*r2, np.cos(angles[1, 0, i])*(l2-r2), 0],  # TMD2
#                   [0, -1, -1, 0, -np.sin(angles[2, 0, i])*r3, np.sin(angles[2, 0, i]) * (l3-r3), 0, np.cos(angles[2, 0, i])*r3, np.cos(angles[2, 0, i])*(l3-r3)],  # TMD3
#                   [0, 0, -1, 0, 0, -np.sin(angles[3, 0, i])*r4, 0, 0, np.sin(angles[3, 0, i])],    # TMD4
#                   [0, 0, 0, 1, 0, 0, 0, 0, 0],    # TRD1 /x
#                   [0, 0, 0, 0, 0, 0, 1, 0, 0],   # TRD1 /y
#                   [0, 0, 0, -1, -1, 0, 0, 0, 0],    # TRD2
#                   [0, 0, 0, 0, 0, 0, -1, -1, 0],    # TRD2
#                   [0, 0, 0, 0, -1, -1, 0, 0, 0],    # TRD3
#                   [0, 0, 0, 0, 0, 0, 0, -1, -1],    # TRD3
#                   [0, 0, 0, 0, 0, -1, 0, 0, 0],  # TRD4
#                   [0, 0, 0, 0, 0, 0, 0, 0, -1]])    # TRD4

#     B = np.array([[sol[i]*l+0*h],   # TMD1
#                   [J2 * angles[1, 2, i]],    # TMD2
#                   [J3 * angles[2, 2, i]],  # TMD3
#                   [J4 * angles[3, 2, i]],  # TMD4
#                   [0],  # TRD1 /x (inutile)
#                   [sol[i]],  # TRD1 /y
#                   [m2 * (acc_cheville[i, 0] - r2 * (angles[1, 2, i] * np.sin(angles[1, 0, i]) + angles[1, 1, i]**2 * np.cos(angles[1, 0, i])))],   # TRD 2 /x
#                   [m2 * (acc_cheville[i, 1] + r2 * (angles[1, 2, i] * np.cos(angles[1, 0, i]) - angles[1, 1, i]**2 * np.sin(angles[1, 0, i]))) + m2 * g],   # TRD 2 /y
#                   [m3 * (acc_genou[i, 0] - r3 * (angles[2, 2, i] * np.sin(angles[2, 0, i]) + angles[2, 1, i]**2 * np.cos(angles[2, 0, i])))],  # TRD 3 /x
#                   [m3 * (acc_genou[i, 1] + r3 * (angles[2, 2, i] * np.cos(angles[2, 0, i]) - angles[2, 1, i]**2 * np.sin(angles[2, 0, i]))) + m3 * g],  # TRD 3 /y
#                   [m4 * (acc_hanche[i, 0] - r4 * (angles[3, 2, i] * np.sin(angles[3, 0, i]) + angles[3, 1, i]**2 * np.cos(angles[3, 0, i])))],  # TRD 4 /x
#                   [m4 * (acc_hanche[i, 1] + r4 * (angles[3, 2, i] * np.cos(angles[3, 0, i]) - angles[3, 1, i]**2 * np.sin(angles[3, 0, i]))) + m4 * g]])  # TRD 4 /y

#     # Résoudre le système linéaire
#     X = np.linalg.lstsq(A, B, rcond=None)[0]

#     # Stocker les résultats
#     N21[i], N32[i], N43[i] = X[0, 0], -X[1, 0], X[2, 0]
#     X21[i], X32[i], X43[i] = X[3, 0], X[4, 0], X[5, 0]
#     Y21[i], Y32[i], Y43[i] = X[6, 0], X[7, 0], X[8, 0]


fig, ax=plt.subplots(2,1,figsize=(8,5), sharex=True, layout="constrained")

temps=np.arange(0, longueur * dt, dt)
ax[0].plot(temps, N21,label="cheville")
ax[0].plot(temps, -N32, label="genou")
ax[0].set(ylabel="Couple (Nm)")
ax[0].grid()
ax[0].legend()
# ax[0].set(xticklabels=[])

ax[1].plot(temps, np.rad2deg(-angles[0,1]+angles[1,1]), label="cheville")
ax[1].plot(temps, -np.rad2deg(-angles[1,1]+angles[2,1]), label="genou")
ax[1].set(xlabel="Temps (s)", ylabel="Vitesse angulaire (°/s)")
ax[1].grid()
# ax[1].legend()
# plt.subplots_adjust(hspace=0) 
# plt.savefig("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Images\\couples_vitesse.png", dpi=300)

# 1 : num de l'ensemble 1, t : tendon, m : muscle

# Force exercée par le muscle et transmise au tendon à tout instant
# On néglige la force du muscle antagoniste
F1 = np.where(N21 >= 0, np.abs(N21) / d1, 0)
F4 = np.where(N32 <= 0, np.abs(N32) / d4, 0)

# Longueur {muscle+tendon} à tout instant
l1=np.sqrt(dA**2-d1**2)+(np.pi-np.arccos(d1/dA)+np.arctan(h/l)-angles[1,0]+angles[0,0]-3*np.pi/4)*d1
l4=np.sqrt(dD**2-d4**2)+(np.pi-np.pi/4-angles[1,0]+angles[2,0]-np.arccos(d4/dD))*d4

# Longueur du tendon
lt_1=l0_1+F1/k1
lt_4=l0_4+F4/k4

# Longueur du muscle
lm_1=l1-lt_1
lm_4=l4-lt_4

# Travail fourni par le muscle (concentrique et excentrique comptés positivement)
# (donc utilisation de la méthode de trapèze avec la valeur absolue des différences)
# ATTENTION : à calculer sur toute la durée de pose du pied au sol
E1m = np.sum(np.abs(np.diff(lm_1)) * (F1[:-1] + F1[1:]) / 2)
E4m = np.sum(np.abs(np.diff(lm_4)) * (F4[:-1] + F4[1:]) / 2)

# Energie stockée par les tendons
# ATTENTION : à calculer uniquement sur la phase d'amorti
E1t=np.trapz(F1, x=lt_1)
E4t=np.trapz(F4, x=lt_4)


print(f"Tendon d'Achille : {E1t} J")
print(f"Tendon du quadri : {E4t} J")

print(f"Mollet : {E1m} J")
print(f"Quadri : {E4m} J")