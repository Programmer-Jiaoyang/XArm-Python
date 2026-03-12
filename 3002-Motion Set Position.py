import time
import random
from scipy.io import savemat 
from xarm.wrapper import XArmAPI 

# TODO
xset = [500, 500, 500, 500, 500]
yset = [0, 0, 0, 0, 0]
velocity= [30, 38, 46, 54, 62]

# TODO
path = "Result/Sphere_Task_Time_R.mat"

# TODO
random_flag = 0
random_task_len = 50

# TODO
save_flag = 1

ip = '192.168.1.245'

arm = XArmAPI(ip)
arm.motion_enable(enable=True)
arm.set_mode(0)
arm.set_state(state=0)

arm.set_position(x=xset[0], y=yset[0], z=450, roll= -180, pitch=0, yaw=45, speed=50, mvacc=50000, wait=True)
time.sleep(2)

print("start")
print("save file path:", path)

start_time = []
end_time = []

print("Task start!")
start_time.append(time.time_ns())
if not random_flag:
    for i in range(len(xset)):
        v= velocity[i]
        poses = [xset[i], yset[i], 120, -180, 0, 45]
        ret = arm.set_position(*poses, speed=v, wait=True)
        poses = [xset[i], yset[i], 440, -180, 0, 45]
        ret = arm.set_position(*poses, speed=v, wait=True)
        print('No. {}, set_position, ret: {}, velocity: {}'.format(i,ret,v))
else:
    for i in range(random_task_len):
        v_rand = random.uniform(30, 90)
        x_rand = random.uniform(480, 620)
        y_rand = random.uniform(-80, 30)
        ret = arm.set_position(x=x_rand, y=y_rand, z=120, roll=-180, pitch=0, yaw=45, speed=v_rand, wait=True)
        ret = arm.set_position(x=x_rand, y=y_rand, z=400, roll=-180, pitch=0, yaw=45, speed=v_rand, wait=True)
        print('No. {}, set_position, ret: {}, velocity: {:.2f}'.format(i, ret, v_rand))
    
end_time.append(time.time_ns())
print("task end!")

time.sleep(2)

arm.set_position(x=xset[0], y=yset[0], z=300, roll= -180, pitch=0, yaw=45, speed=50, mvacc=50000, wait=True)
arm.disconnect()

start = {'task_start_time': start_time,'task_end_time': end_time}

if save_flag:
    savemat(path, start)
    print("File saved, path:",path)