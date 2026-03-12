import time
import socket
import struct
import math

from scipy.io import savemat

# TODO
file = "Result/Sphere_State_Data_R.mat"

# Robot IP
robot_ip = '192.168.1.245'

# 30000 in 200Hz, 30003 in 100Hz
robot_port = 30000

class Timer:
    def __init__(self):
        self._offset_ns = time.time_ns() - time.perf_counter_ns()

    def time_ns(self):
        return self._offset_ns + time.perf_counter_ns()

timer = Timer()

def bytes_to_fp32(bytes_data, is_big_endian=False):
    return struct.unpack('>f' if is_big_endian else '<f', bytes_data)[0]

def bytes_to_fp32_list(bytes_data, n=0, is_big_endian=False):
    ret = []
    count = n if n > 0 else len(bytes_data) // 4
    for i in range(count):
        ret.append(bytes_to_fp32(bytes_data[i * 4: i * 4 + 4], is_big_endian))
    return ret

def bytes_to_u32(data):
    data_u32 = data[0] << 24 | data[1] << 16 | data[2] << 8 | data[3]
    return data_u32

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.setblocking(True)
sock.settimeout(1)
sock.connect((robot_ip, robot_port))

buffer = sock.recv(4)
while len(buffer) < 4:
    buffer += sock.recv(4 - len(buffer))
size = bytes_to_u32(buffer[:4])

try:
    # Create variable to save data
    angle=list()
    velocity=list()
    current=list()
    torque=list()
    localtime=list()

    print("Program start!")
    print("Save file path:",file)
    time.sleep(1)
    print("Start recoding!")

    start = time.time()

    # The main loop
    while True:
        buffer += sock.recv(size - len(buffer))
        timetemp = timer.time_ns()
        if len(buffer) < size:
            continue
        data = buffer[:size]
        buffer = buffer[size:]

        angle.append([math.degrees(x) for x in bytes_to_fp32_list(data[116:144])])
        velocity.append(bytes_to_fp32_list(data[144:172]))
        current.append(bytes_to_fp32_list(data[200:228]))
        torque.append(bytes_to_fp32_list(data[228:256]))
        localtime.append(timetemp)

except KeyboardInterrupt:
    total_time = time.time()-start
    state = {"angle":angle,"velocity":velocity,"current":current,"torque":torque,"localtime":localtime}
    savemat(file, state)

    print("Program ended")
    print("Total time:",str(total_time))
    print("File saved, path:",file)
    pass
