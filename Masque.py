import cv2
import numpy as np
from tkinter import Tk, Scale, HORIZONTAL, Label, Frame

a=13
dossier="C:\\Users\\juli1\\Bureau\\Vidéo\\traité"+f"{a}.mp4"
n=45 # nb images

def nothing(x):
    pass


def update_mask():
    h_min = h_min_scale.get()
    s_min = s_min_scale.get()
    v_min = v_min_scale.get()
    h_max = h_max_scale.get()
    s_max = s_max_scale.get()
    v_max = v_max_scale.get()

    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])

    for i, frame in enumerate(resized_frames):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, lower, upper)
        result = cv2.bitwise_and(frame, frame, mask=mask)
        cv2.imshow(f'image{i + 1}', result)



cap = cv2.VideoCapture(dossier)

# Get total number of frames
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

# Calculate the indices of the frames to extract
frame_indices = [i * total_frames // (n + 1) for i in range(1, n + 1)]

# Extract frames
frames = []
for idx in frame_indices:
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ret, frame = cap.read()
    if ret:
        frames.append(frame)

# Resize frames for display purposes
resized_frames = [cv2.resize(frame, (400, 700)) for frame in frames]

# Create windows for each frame
for i in range(n):
    cv2.namedWindow(f'image{i + 1}')

# Create Tkinter window for sliders
root = Tk()
root.title('HSV Adjustments')

# Define frame for better layout
slider_frame = Frame(root)
slider_frame.pack()

# Create sliders with larger width
slider_width = 30

Label(slider_frame, text='HMin').pack()
h_min_scale = Scale(slider_frame, from_=0, to=179, orient=HORIZONTAL,
                    command=lambda x: update_mask(), length=slider_width*10)
h_min_scale.pack()
Label(slider_frame, text='SMin').pack()
s_min_scale = Scale(slider_frame, from_=0, to=255, orient=HORIZONTAL,
                    command=lambda x: update_mask(), length=slider_width*10)
s_min_scale.pack()
Label(slider_frame, text='VMin').pack()
v_min_scale = Scale(slider_frame, from_=0, to=255, orient=HORIZONTAL,
                    command=lambda x: update_mask(), length=slider_width*10)
v_min_scale.pack()
Label(slider_frame, text='HMax').pack()
h_max_scale = Scale(slider_frame, from_=0, to=179, orient=HORIZONTAL,
                    command=lambda x: update_mask(), length=slider_width*10)
h_max_scale.pack()
Label(slider_frame, text='SMax').pack()
s_max_scale = Scale(slider_frame, from_=0, to=255, orient=HORIZONTAL,
                    command=lambda x: update_mask(), length=slider_width*10)
s_max_scale.pack()
Label(slider_frame, text='VMax').pack()
v_max_scale = Scale(slider_frame, from_=0, to=255, orient=HORIZONTAL,
                    command=lambda x: update_mask(), length=slider_width*10)
v_max_scale.pack()

# Set default values
h_max_scale.set(179)
s_max_scale.set(255)
v_max_scale.set(255)

while True:
    update_mask()
    root.update_idletasks()
    root.update()
    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()
cap.release()
root.destroy()
