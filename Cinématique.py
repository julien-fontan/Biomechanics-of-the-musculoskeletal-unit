from matplotlib.animation import FuncAnimation
from scipy.interpolate import interp1d
import cv2  # traitement vidéo
from scipy.signal import butter, filtfilt   # filtrage
import numpy as np
import matplotlib.pyplot as plt

dossier="C:\\Users\\juli1\\Bureau\\Vidéo\\traité"

def creer_ou_modifier_fichier(nom_fichier, nouvelle_valeur):
    try:
        # Vérifier si le fichier existe
        try:
            with open(nom_fichier, 'r') as fichier:
                contenu = fichier.read().strip()
        except FileNotFoundError:
            contenu = None

        # Si le fichier n'existe pas, écrire la nouvelle valeur
        if contenu is None:
            with open(nom_fichier, 'w') as fichier:
                fichier.write(nouvelle_valeur)
            print(f"Fichier '{nom_fichier}' créé avec la valeur '{nouvelle_valeur}'.")
        else:
            # Si le fichier existe, modifier le terme avant la première virgule
            termes = contenu.split(',', 1)
            if len(termes) > 1:
                termes[0] = nouvelle_valeur
                nouveau_contenu = ','.join(termes)
            else:
                # Cas où il n'y a pas de virgule dans le fichier existant
                nouveau_contenu = nouvelle_valeur

            with open(nom_fichier, 'w') as fichier:
                fichier.write(nouveau_contenu)
            print(f"Fichier '{nom_fichier}' modifié : {nouveau_contenu}")
    except Exception as e:
        print(f"Une erreur s'est produite : {e}")


# Calcule la distance entre deux points du plan
def distance(pt1, pt2):
    return np.sqrt((pt1[0] - pt2[0]) ** 2 + (pt1[1] - pt2[1]) ** 2)

# Calcule l'angle orienté entre 3 points
def angle(pt1, pt2, pt3):
    '''Calculer des angles orientés, dans le repère de l'image :
    (0,0) sur le bord supérieur gauche'''
    angle1 = np.arctan2(pt1[1]-pt2[1], pt1[0]-pt2[0])
    angle2 = np.arctan2(pt3[1]-pt2[1], pt3[0]-pt2[0])
    # enlever le - pour avoir l'angle dans le repère cartésien
    return -(angle2-angle1)

# Filtrage  (15 Hz)
def butter_lowpass(cutoff, fs, order=5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return b, a

def lowpass_filter(data, cutoff, fs, order=5):
    b, a = butter_lowpass(cutoff, fs, order=order)
    y = filtfilt(b, a, data, axis=1)
    return y

# Renvoie les coordonées des potentiels marqueurs corporels, la liste permettant de déduire
# l'instant de synchronisme avec la balance, l'échelle de la vidéo, et la fréquence
# d'échantilonnage de la caméra
def tracking(video_path, c_marqueurs, c_repere, c_synchro, taille_ref, sens):
    cap = cv2.VideoCapture(video_path)

    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))

    # print(
    #     f"Video details: {frame_count} frames, {frame_width}x{frame_height} at {fps} FPS")

    list_marqueurs = []
    list_synchro = []

    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if sens == "gauche":    # si le sujet court vers la gauche
            frame = cv2.flip(frame, 1)

        # Détection marqueurs principaux
        list_marqueurs.append(mask(frame, c=c_marqueurs, r=False))

        # Détection instant de synchronisme
        synchro = mask(frame, c=c_synchro, r=False)
        if synchro:
            list_synchro.append(max(synchro,key=lambda x: x[1]))
        else :
            list_synchro.append((0,0))

        # Calcul de l'échelle (à la moitié de la vidéo)
        if frame_idx == frame_count//2:
            points = mask(frame, c=c_repere, r=True)
            if len(points) == 2:
                distance1 = distance(points[0], points[1])
                echelle = taille_ref / distance1   # mètre/pixel
            else:
                echelle = None
                print("Repère non détecté")

        frame_idx += 1
        # if frame_idx % 100 == 0:
        #     print(f"Processed {frame_idx}/{frame_count} frames")

    cap.release()

    return list_marqueurs, list_synchro, echelle, frame_height, fps

# Permet de détecter certaines couleurs, et de renvoyer le barycentre
# des groupes de point détectés
def mask(frame, c, r):
    # frame : image étudiée, c : spécifie la couleur à chercher,
    # r : on recherche le repère uniquement en bas de l'image
    # Conversion de l'image dans le HSV colorplace

    if r == True:
        height, width, _ = frame.shape
        lower_third = frame[int(2 * height / 3):height, 0:width]
        hsv = cv2.cvtColor(lower_third, cv2.COLOR_BGR2HSV)

    else:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Conversion vers le domaine HSV d'OpenCV
    # Hue: 0-360 -> 0-179 (diviser par 2)
    # Saturation: 0-100 -> 0-255 (multiplier par 2.55)
    # Value (Brightness): 0-100 -> 0-255 (multiplier par 2.55)

    if c == "red":
        lower1 = np.array([174, 190, 115])
        upper1 = np.array([179, 255, 255])

        lower2 = np.array([0, 127, 127])
        upper2 = np.array([0, 255, 255])

        mask1 = cv2.inRange(hsv, lower1, upper1)
        mask2 = cv2.inRange(hsv, lower2, upper2)
        # mask = mask1 | mask2
        mask=mask1

    if c == "blue":
        lower = np.array([83, 188, 131])
        upper = np.array([112, 255, 255])
        mask = cv2.inRange(hsv, lower, upper)

    if c == "green":
        lower = np.array([35, 107, 28])
        upper = np.array([84, 255, 255])
        mask = cv2.inRange(hsv, lower, upper)

    if c == None:
        return []

    # Cherche les contours du masque
    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    points = []
    
    a=5
    if c=="red" or c=="blue":
        a=20

    for contour in contours:
        if cv2.contourArea(contour) > a:  # Filtre les petits contours
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                if r == True:
                    cx += 0
                    cy += int(2 * height / 3)
                    points.append((cx, cy))
                else:
                    points.append((cx, cy))

    return points

# Fonction permettant d'identifier les marqueurs parmi les 5 points trouvés
def identification(list):
    # A chaque image où il y a 5 points rouges, on trouve les 3 points les plus
    # hauts,et les 2 points les plus bas (en moyenne)
    points = []
    for frame in list:
        if len(frame) == 5:    # 5 points trouvés sur l'image
            sorted_points = sorted(frame, key=lambda point: point[1])
            # en repère cartésien, il faudrait trier en sens inverse (reverse=True)
            tronc = sorted_points[0]
            hanche = sorted_points[1]

        # Différenciation genou - cheville - métatarse

            lower_points = sorted_points[-3:]
            d1 = distance(lower_points[0], lower_points[1])
            d2 = distance(lower_points[0], lower_points[2])
            d3 = distance(lower_points[1], lower_points[2])

            # Identifier le point le plus éloigné des deux autres (genou)
            if d1 <= d2 and d1 <= d3:
                genou = lower_points[2]
                pt1, pt2 = lower_points[0], lower_points[1]
            elif d3 <= d1 and d3 <= d2:
                genou = lower_points[0]
                pt1, pt2 = lower_points[1], lower_points[2]
            else:
                genou = lower_points[1]
                pt1, pt2 = lower_points[0], lower_points[2]

            # Différenciation cheville - métatarse : l'angle métatarse-cheville-genou
            # est tj positif si le sujet court vers la droite
            angle1 = angle(pt1, pt2, genou)
            if angle1 >= 0:
                metatarse, cheville = pt1, pt2
            else:
                metatarse, cheville = pt2, pt1
            points.append([metatarse, cheville, genou, hanche, tronc])

        else:
            points.append([(np.nan, np.nan)]*5)

    return np.array(points, dtype=float)


def cinematique(video_path, c_marqueurs, c_repere, c_synchro, taille_ref, sens):
    marqueurs, synchro, echelle, frame_height, fps = tracking(
        video_path, c_marqueurs, c_repere, c_synchro, taille_ref, sens)
    # print(marqueurs)
    print(synchro)
    positions = identification(marqueurs)
    positions = np.transpose(positions, (1, 0, 2))
    # passage des coordonnées de l'image aux coordonnées cartésiennes
    # (origine en bas à gauche)
    positions[:, :, 1] = frame_height - positions[:, :, 1]
    dt = 1/fps

    # Filtrage
    nans = np.isnan(positions[0, :, 0])
    not_nans = ~nans    # True si valeur existante
    if np.any(nans):
        idx1 = np.argmax(not_nans)
        idx2 = len(not_nans) - 1 - np.argmax(not_nans[::-1])
    positions = positions[:, idx1:idx2+1, :]

    # A SUPPRIMER !!!
    def interpolate(data):
        for i in range(data.shape[0]):
            for j in range(data.shape[2]):  # Parcourir les dimensions internes
                array = data[i, :, j]
                x = np.arange(len(array))
                f = interp1d(x[not_nans[idx1:idx2+1]], array[not_nans[idx1:idx2+1]],
                             kind='linear', fill_value='extrapolate')
                data[i, :, j] = f(x)
        return data
    interpolate(positions)

    # Fréquence de coupure (< 1/2 fe), avec freq d'échantillonnage=fps
    cutoff = 15
    positions = lowpass_filter(positions, cutoff, fps)

    # Calcul des angles
    θ1_0 = np.arctan2(positions[1,:,1]-positions[0,:,1],
                      positions[1,:,0]-positions[0,:,0])
    θ1_1 = np.gradient(θ1_0, dt)
    θ1_2 = np.gradient(θ1_1, dt)

    θ2_0 = np.arctan2(positions[2,:,1]-positions[1,:,1],
                      positions[2,:,0]-positions[1,:,0])
    θ2_1 = np.gradient(θ2_0, dt)
    θ2_2 = np.gradient(θ2_1, dt)
    θ3_0 = np.arctan2(positions[3,:,1]-positions[2,:,1],
                      positions[3,:,0]-positions[2,:,0])
    θ3_1 = np.gradient(θ3_0, dt)
    θ3_2 = np.gradient(θ3_1, dt)
    θ4_0 = np.arctan2(positions[4,:,1]-positions[3,:,1],
                      positions[4,:,0]-positions[3,:,0])
    θ4_1 = np.gradient(θ4_0, dt)
    θ4_2 = np.gradient(θ4_1, dt)

    if synchro:
        idx_synchro = synchro.index(max(synchro,key=lambda x: x[1]))
        if idx1-idx_synchro > 0:
            diff = idx1-idx_synchro
        else:
            diff = None
    else:
        diff = None

    time = np.arange(0, np.shape(positions)[1], dt)
    angles = np.array([[θ1_0,θ1_1,θ1_2], [θ2_0,θ2_1,θ2_2],
                       [θ3_0,θ3_1,θ3_2],[θ4_0, θ4_1, θ4_2]])

    if echelle != None:
        positions *= echelle  # positions est désormais en mètres
    else :
        print("Pas d'échelle")

    return positions, angles, diff


taille_ref = 1  # longueur réelle de la référence
for i in range(13,14):   # 14 : nb de vidéos
    video_path = dossier+f"{i}.mp4"
    positions, angles, diff = cinematique(video_path, "green", "blue", "red", taille_ref, sens="droite")
    print("{} : {}".format(i,diff))

    # fichier des métadonnées
    fichier=dossier+f"{i}_info.txt"
    creer_ou_modifier_fichier(fichier, str(diff))

    np.save(dossier+f"{i}_pos", positions)
    np.save(dossier+f"{i}_ang", angles)



# a=13
# video_path = dossier+f"{a}.mp4"
# positions, angles, diff, synchro = cinematique(video_path, "green", "blue", "red", taille_ref, sens="droite")
# print(diff)

# fig,ax=plt.subplots()
# ax.scatter(synchro[:][0],synchro[:][1])
# plt.show()


# Positions
# fig, ax = plt.subplots(figsize=(4,8))
# ax.plot(positions[0, :, 0], positions[0, :, 1], label="metatarse")
# ax.plot(positions[1, :, 0], positions[1, :, 1], label="cheville")
# ax.plot(positions[2, :, 0], positions[2, :, 1], label="genou")
# ax.plot(positions[3, :, 0], positions[3, :, 1], label="hanche")
# ax.plot(positions[4, :, 0], positions[4, :, 1], label="buste")
# ax.legend()
# plt.show()

# Vitesses angulaires
# angles=np.rad2deg(angles)
# fig, ax = plt.subplots(figsize=(7,4))
# ax.plot(angles[0, 1,deb:fin], label="cheville")   # revoir
# ax.plot(angles[1,1,20:60], label="genou")
# # ax.plot(angles[2, 1,20:60], label="hanche")
# ax.legend()
# plt.show()

# # calculer les bons angles et les tracer