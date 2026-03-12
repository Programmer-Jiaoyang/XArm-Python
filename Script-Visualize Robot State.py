import numpy as np
import scipy.io as sio
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter, butter, filtfilt

plot_flag = 1

data = sio.loadmat(f'Result/Robot_Parameter_Identification_1.mat')

ang = data['angle'][:,:6]                    # degree
vel = data['velocity'][:,:6]                 # rad/s
tor = data['torque'][:,:6]                   # Nm

time_ns = data['localtime'].transpose()      
time = time_ns * 1e-9                        
time = time - time[0]                        # s

dt = np.mean(np.diff(time.flatten()))
print("Average Sampling Frequency (Hz)", 1/dt)

acc = np.gradient(vel, dt, axis=0)
vel_filtered = savgol_filter(vel, window_length=21, polyorder=3, axis=0)
acc_filter = np.gradient(vel_filtered, dt, axis=0)

# tor_filtered = savgol_filter(tor, window_length=11, polyorder=3, axis=0)

fs = 1/dt  
fc = 10 
b, a = butter(2, fc/(fs/2), btype='low')
tor_filtered = filtfilt(b, a, tor, axis=0)

if plot_flag:
    plt.figure(figsize=(12, 6))
    plt.plot(time, ang)
    plt.title('Joint Angle')
    plt.legend(['Joint 1', 'Joint 2', 'Joint 3', 'Joint 4', 'Joint 5', 'Joint 6'])
    plt.show()

    plt.figure(figsize=(12,6))
    for j in range(6):
        plt.subplot(3,2,j+1)
        plt.plot(time, vel[:,j], label='Joint Velocity')
        plt.plot(time, vel_filtered[:,j], label='Filtered Joint velocity', linestyle='--')
        plt.title(f'Joint {j+1} Velocity Comparison')
        plt.xlabel('Time (s)')
        plt.ylabel('Velocity (mm/s)')
        plt.legend()
        plt.grid()
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(12,6))
    for j in range(6):
        plt.subplot(3,2,j+1)
        plt.plot(time, tor[:,j], label='Joint Torque')
        plt.plot(time, tor_filtered[:,j], label='Filtered Joint Torque', linestyle='--')
        plt.title(f'Joint {j+1} Torque Comparison')
        plt.xlabel('Time (s)')
        plt.ylabel('Torque (Nm)')
        plt.legend()
        plt.grid()
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(12,6))
    for j in range(6):
        plt.subplot(3,2,j+1)
        plt.plot(time, acc[:,j], label='Joint Velocity')
        plt.plot(time, acc_filter[:,j], label='Filtered Joint Acceleration', linestyle='--')
        plt.title(f'Joint {j+1} Acc Comparison')
        plt.xlabel('Time (s)')
        plt.ylabel('Acc (mm/s^2)')
        plt.legend()
        plt.grid()
    plt.tight_layout()
    plt.show()
