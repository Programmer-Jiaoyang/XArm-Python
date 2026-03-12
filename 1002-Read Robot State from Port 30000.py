import socket
import struct
import math
import time

robot_ip = '192.168.1.245'

# 30000 in 200Hz, 30003 in 100Hz
robot_port = 30000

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

# 创建socket连接控制盒
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.setblocking(True)
sock.settimeout(1)
sock.connect((robot_ip, robot_port))

buffer = sock.recv(4)
while len(buffer) < 4:
    buffer += sock.recv(4 - len(buffer))
size = bytes_to_u32(buffer[:4])

for i in range(100):
    buffer += sock.recv(size - len(buffer))
    if len(buffer) < size:
        continue
    data = buffer[:size]
    buffer = buffer[size:]
    
    angle = [math.degrees(x) for x in bytes_to_fp32_list(data[116:144])]
    velocity = bytes_to_fp32_list(data[144:172])
    current = bytes_to_fp32_list(data[200:228])
    torque = bytes_to_fp32_list(data[228:256])
    
    print('Joint Angle:', len(angle))
    # print('Joint Velocity', len(velocity))
    # print('Joint Current:', len(current))
    # print('Joint Torque:', len(torque))
    print('\n')
    
    print('Joint Angle:', angle)
    # print('Joint Velocity', velocity)
    # print('Joint Current:',current)
    # print('Joint Torque:', torque)

    time.sleep(0.5)