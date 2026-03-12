import time
import numpy as np
from xarm.wrapper import XArmAPI 

ip = '192.168.1.245'

arm = XArmAPI(ip)
arm.motion_enable(enable=True)
arm.set_mode(0)
arm.set_state(state=0)
arm.reset(wait=True)
time.sleep(1)

amplitude = [90, 20, 30, 40, 20, 90]        
offset = [0, 0, -100, 0, 50, 10]     
freq = [0.159, 0.0796, 0.111, 0.048, 0.064, 0.064]
phase = [0, np.pi/4, np.pi/2, 0, np.pi/6, np.pi/8] 
T_total = 125  
dt = 0.02    

# angles_start = [offset[i] + amplitude[i] * np.sin(phase[i]) for i in range(6)]
# print(angles_start)

arm.set_position(x=517.7, y=0, z=299.9, roll=177.1, pitch=2.9, yaw=-44.5, wait=True)
time.sleep(1)

arm.set_mode(4)  
arm.set_state(0)
print("Switched to velocity mode")
time.sleep(1)

start_time = time.time()

print("Task start!")

try:
    while time.time() - start_time < T_total:
        t = time.time() - start_time

        # ---------------- Compute desired angles ----------------
        angles = [offset[i] + amplitude[i] * np.sin(2 * np.pi * freq[i] * t + phase[i]) for i in range(6)]

        # ---------------- Compute joint velocities ----------------
        velocities = [amplitude[i] * 2 * np.pi * freq[i] * np.cos(2 * np.pi * freq[i] * t + phase[i]) for i in range(6)]

        # ---------------- Send velocity command ----------------
        arm.vc_set_joint_velocity(velocities)

        time.sleep(dt)

finally:
    arm.vc_set_joint_velocity([0, 0, 0, 0, 0, 0])
    arm.disconnect()
    print("Task finished.")