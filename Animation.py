import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

a=12
indice_deb=600
# longueur=26
dossier="C:\\Users\\juli1\\Bureau\\Vidéo\\traité\\"
positions = np.load(dossier+f"{a}_pos.npy")

print(np.max(positions[0, indice_deb:,1])-np.min(positions[0, indice_deb:,1]))

positions=positions[:,indice_deb:,:]
# # positions=positions[:,indice_deb:indice_deb+longueur,:]
# fig, ax = plt.subplots(figsize=(4,8))
points = []
lines = []
labels = ["métatarse", "cheville", "genou", "hanche", "épaule"]
colors = ["dodgerblue", "blue", "green", "red", "orange"]  # Couleurs spécifiques

# # Initialiser les points pour chaque partie du corps avec les couleurs spécifiques
# for label, color in zip(labels, colors):
#     point, = ax.plot([], [], 'o', label=label, color=color, markersize=10)
#     points.append(point)

# # Initialiser les lignes pour relier les points (utiliser la couleur noire par défaut)
# for _ in range(len(labels) - 1):
#     line, = ax.plot([], [], 'k-')
#     lines.append(line)

# # Définir les limites de l'axe en fonction des positions
# ax.set_xlim(np.min(positions[:, :, 0]), np.max(positions[:, :, 0]))
# ax.set_ylim(np.min(positions[:, :, 1]), np.max(positions[:, :, 1]))

# # Inverser la légende
# handles, labels = ax.get_legend_handles_labels()
# ax.legend(handles[::-1], labels[::-1])

# def init():
#     """Initialisation des points et des lignes pour l'animation"""
#     for point in points:
#         point.set_data([], [])
#     for line in lines:
#         line.set_data([], [])
#     return points + lines

# def update(frame):
#     """Mise à jour des points et des lignes pour chaque frame"""
#     for i, point in enumerate(points):
#         point.set_data(positions[i, frame, 0], positions[i, frame, 1])

#     for i, line in enumerate(lines):
#         xdata = [positions[i, frame, 0], positions[i + 1, frame, 0]]
#         ydata = [positions[i, frame, 1], positions[i + 1, frame, 1]]
#         line.set_data(xdata, ydata)

#     return points + lines

# # Créer l'animation
# ani = FuncAnimation(
#     fig, update, frames=positions.shape[1], init_func=init, blit=True, interval=40)

# plt.show()








# num_frames = positions.shape[1]  # Nombre total de frames
# frames_to_plot = 3  # Nombre de frames à tracer

# fig, axs = plt.subplots(1, frames_to_plot, figsize=(frames_to_plot * 1.2, 3.2), sharey=True)

# # Déterminer les indices des frames à tracer régulièrement
# frame_indices = np.linspace(0, num_frames - 1, frames_to_plot, dtype=int)

# # Boucle pour tracer chaque frame sur un sous-graphique
# for i, idx in enumerate(frame_indices):
#     ax = axs[i]  # Sélectionner le sous-graphique actuel
#     ax.set_xlim(np.min(positions[:, :, 0]*(1-1/15)), np.max(positions[:, :, 0]*(1+1/15)))

#     # Tracer les points pour chaque partie du corps avec les couleurs spécifiques et la taille des marqueurs
#     for j in range(len(labels)):
#         ax.plot(positions[j, idx, 0], positions[j, idx, 1], 'o', label=labels[j], color=colors[j], markersize=9)

#     # Tracer les lignes pour relier les points
#     for j in range(len(labels) - 1):
#         xdata = [positions[j, idx, 0], positions[j + 1, idx, 0]]
#         ydata = [positions[j, idx, 1], positions[j + 1, idx, 1]]
#         ax.plot(xdata, ydata, 'k-')

#     if i == frames_to_plot - 1:
#         # Inverser la légende sur le dernier sous-graphique
#         handles, labels = ax.get_legend_handles_labels()
#         # Placer la légende à l'intérieur de la figure en haut à droite
#         ax.legend(handles[::-1], labels[::-1], loc='upper left', bbox_to_anchor=(1, 1))

#     # Supprimer les ticks sur l'axe y pour tous les sous-graphiques sauf le premier
#     if i != 0:
#         ax.tick_params(axis='y', which='both', left=False, labelleft=False)
#     ax.tick_params(axis='both', which='both', bottom=False, left=False, labelbottom=False, labelleft=False)

#     ax.patch.set_alpha(0)

# # Définir l'axe x commun et ajuster les limites en y
# for ax in axs:
#     ax.set_ylim(np.min(positions[:, :, 1]*(1-1/8)), np.max(positions[:, :, 1])*(1+1/15))

# # Ajuster automatiquement la disposition des sous-graphiques
# fig.tight_layout()
# fig.subplots_adjust(wspace=0)  # Pas d'espace entre les sous-graphiques
# fig.patch.set_alpha(0)
# # plt.savefig("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Images\\decompo_mvmt.png", dpi=300)
# plt.show()






# num_frames = positions.shape[1]  # Nombre total de frames
# frames_to_plot = 3  # Nombre de frames à tracer

# fig, axs = plt.subplots(1, frames_to_plot, figsize=(frames_to_plot * 1, 4), sharey=True)

# # Déterminer les indices des frames à tracer régulièrement
# frame_indices = np.linspace(0, num_frames - 1, frames_to_plot, dtype=int)

# # Boucle pour tracer chaque frame sur un sous-graphique
# for i, idx in enumerate(frame_indices):
#     ax = axs[i]  # Sélectionner le sous-graphique actuel
#     ax.set_xlim(np.min(positions[:, :, 0] * (1 - 1/15)), np.max(positions[:, :, 0] * (1 + 1/15)))

#     # Tracer les points pour chaque partie du corps avec les couleurs spécifiques et la taille des marqueurs
#     for j in range(len(labels)):
#         ax.plot(positions[j, idx, 0], positions[j, idx, 1], 'o', label=labels[j], color=colors[j], markersize=9)

#     # Tracer les lignes pour relier les points
#     for j in range(len(labels) - 1):
#         xdata = [positions[j, idx, 0], positions[j + 1, idx, 0]]
#         ydata = [positions[j, idx, 1], positions[j + 1, idx, 1]]
#         ax.plot(xdata, ydata, 'k-')

#     # Supprimer les ticks sur l'axe y pour tous les sous-graphiques sauf le premier
#     if i != 0:
#         ax.tick_params(axis='y', which='both', left=False, labelleft=False)
#     ax.tick_params(axis='both', which='both', bottom=False, left=False, labelbottom=False, labelleft=False)

#     ax.patch.set_alpha(0)

# # Définir l'axe x commun et ajuster les limites en y
# for ax in axs:
#     ax.set_ylim(np.min(positions[:, :, 1] * (1 - 1/8)), np.max(positions[:, :, 1]) * (1 + 1/15))

# # Obtenir les handles et labels pour la légende
# handles, labels = axs[-1].get_legend_handles_labels()

# # Ajouter la légende en bas de la figure
# fig.legend(handles[::-1], labels[::-1], loc='lower center', ncol=2, bbox_to_anchor=(0.5, -0.15))

# # Ajuster automatiquement la disposition des sous-graphiques
# fig.tight_layout(rect=[0, 0.1, 1, 1])  # Laisser de l'espace en bas pour la légende
# fig.subplots_adjust(wspace=0)  # Pas d'espace entre les sous-graphiques
# fig.patch.set_alpha(0)
# plt.savefig("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Images\\decompo_mvmt.png", dpi=300)







import matplotlib.pyplot as plt
import numpy as np

num_frames = positions.shape[1]  # Nombre total de frames
frames_to_plot = 3  # Nombre de frames à tracer

fig, axs = plt.subplots(1, frames_to_plot, figsize=(frames_to_plot * 0.8, 4), sharey=True)

# Déterminer les indices des frames à tracer régulièrement
frame_indices = np.linspace(0, num_frames - 1, frames_to_plot, dtype=int)

# Boucle pour tracer chaque frame sur un sous-graphique
for i, idx in enumerate(frame_indices):
    ax = axs[i]  # Sélectionner le sous-graphique actuel
    ax.set_xlim(np.min(positions[:, :, 0] * (1 - 1/15)), np.max(positions[:, :, 0] * (1 + 1/15)))

    # Tracer les points pour chaque partie du corps avec les couleurs spécifiques et la taille des marqueurs
    for j in range(len(labels)):
        ax.plot(positions[j, idx, 0], positions[j, idx, 1], 'o', label=labels[j], color=colors[j], markersize=9)

    # Tracer les lignes pour relier les points
    for j in range(len(labels) - 1):
        xdata = [positions[j, idx, 0], positions[j + 1, idx, 0]]
        ydata = [positions[j, idx, 1], positions[j + 1, idx, 1]]
        ax.plot(xdata, ydata, 'k-')

    # Supprimer les ticks sur l'axe y pour tous les sous-graphiques sauf le premier
    if i != 0:
        ax.tick_params(axis='y', which='both', left=False, labelleft=False)
    ax.tick_params(axis='both', which='both', bottom=False, left=False, labelbottom=False, labelleft=False)

    ax.patch.set_alpha(0)

# Définir l'axe x commun et ajuster les limites en y
for ax in axs:
    ax.set_ylim(np.min(positions[:, :, 1] * (1 - 1/8)), np.max(positions[:, :, 1]) * (1 + 1/15))

# Obtenir les handles et labels pour la légende
handles, labels = axs[-1].get_legend_handles_labels()

# Ajouter la légende en bas de la figure
fig.legend(handles[::-1], labels[::-1], loc='lower center', ncol=1, bbox_to_anchor=(0.5, -0.07))

# Ajuster automatiquement la disposition des sous-graphiques
fig.tight_layout(rect=[0, 0.2, 1, 1])  # Laisser plus d'espace en bas pour la légende
fig.subplots_adjust(wspace=0)  # Pas d'espace entre les sous-graphiques
fig.patch.set_alpha(0)

plt.savefig("C:\\Users\\juli1\\Documents\\Spé\\TIPE\\Images\\decompo_mvmt.png", dpi=300, bbox_inches='tight')
plt.show()
