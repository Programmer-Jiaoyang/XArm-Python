import os
import sys
import time
import matplotlib.pyplot as plt
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))


from xarm.wrapper import XArmAPI
from scipy.io import savemat

def print_robot_attribute(arm):
    print("")
    print('* angles:', arm.angles)
    print("")
    print('* joints_torque:', arm.joints_torque)
    print("")
    print('* joints_velocity:', arm.realtime_joint_speeds)
    print("")
    
def reset_with_sensor(arm):
    arm.set_position(x=549.8, y=2.3, z=281, roll= -178.6, pitch=1.3, yaw=41.5, speed=100, wait=True)
  
# configure the ip
ip = '192.168.1.245'

# robot initialization           
arm = XArmAPI(ip)
arm.motion_enable(enable=True)
arm.set_mode(0)
arm.set_state(state=0)

if __name__ == '__main__':
    try:
        print("Program start!")
        start = time.time()
        
        while time.time()-start<60:
            print_robot_attribute(arm)
            time.sleep(0.2)
                      
    except KeyboardInterrupt:
        arm.disconnect()
        print("Program ended")
        pass