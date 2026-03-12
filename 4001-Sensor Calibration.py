import time
import serial
import minimalmodbus as mm
import libscrc
import numpy as np

from math import *


def forceFromSerialMessage(serialMessage,zeroRef=[0,0,0,0,0,0]):
  forceTorque=[0,0,0,0,0,0]
  forceTorque[0]=round(int.from_bytes(serialMessage[2:4], byteorder='little', signed=True)/100-zeroRef[0],2)
  forceTorque[1]=round(int.from_bytes(serialMessage[4:6], byteorder='little', signed=True)/100-zeroRef[1],2)
  forceTorque[2]=round(int.from_bytes(serialMessage[6:8], byteorder='little', signed=True)/100-zeroRef[2],2)
  forceTorque[3]=round(int.from_bytes(serialMessage[8:10], byteorder='little', signed=True)/1000-zeroRef[3],2)
  forceTorque[4]=round(int.from_bytes(serialMessage[10:12], byteorder='little', signed=True)/1000-zeroRef[4],2)
  forceTorque[5]=round(int.from_bytes(serialMessage[12:14], byteorder='little', signed=True)/1000-zeroRef[5],2)
  return forceTorque

def crcCheck(serialMessage):
  checkResult = False
  crc = int.from_bytes(serialMessage[14:16], byteorder='little', signed=False)
  crcCalc = libscrc.modbus(serialMessage[0:14])
  if crc == crcCalc:
    checkResult = True
  return checkResult

BAUDRATE=19200
BYTESIZE=8
PARITY="N"
STOPBITS=1
TIMEOUT=1
PORTNAME="COM3"
SLAVEADDRESS=9

if __name__ == '__main__':

    ser=serial.Serial(port=PORTNAME, baudrate=BAUDRATE, bytesize=BYTESIZE, parity=PARITY, stopbits=STOPBITS, timeout=TIMEOUT)
    packet = bytearray()
    sendCount=0
    while sendCount<50:
      packet.append(0xff)
      sendCount=sendCount+1
    ser.write(packet)
    ser.close()
    del packet
    del sendCount    
    del ser
  
    mm.BAUDRATE=BAUDRATE
    mm.BYTESIZE=BYTESIZE
    mm.PARITY=PARITY
    mm.STOPBITS=STOPBITS
    mm.TIMEOUT=TIMEOUT

    ft300=mm.Instrument(PORTNAME, slaveaddress=SLAVEADDRESS)
    ft300.close_port_after_each_call=True

    registers=ft300.write_register(410,0x0200)
    del ft300
    
    ser=serial.Serial(port=PORTNAME, baudrate=BAUDRATE, bytesize=BYTESIZE, parity=PARITY, stopbits=STOPBITS, timeout=TIMEOUT)
    startTime=time.time()
    
    STARTBYTES = bytes([0x20,0x4e])
    
    data1 = ser.read_until(STARTBYTES)
    
    zeroRef_dic = []
    for i in range (100):
      data_next = ser.read_until(STARTBYTES)
      dataArray = bytearray(data_next)
      dataArray = STARTBYTES+dataArray[:-2]
      if crcCheck(dataArray) is False:
        raise Exception("CRC ERROR: Serial message and the CRC does not match")
      zeroRef_dic.append(forceFromSerialMessage(dataArray))
    zeroRef = [sum(component) / len(zeroRef_dic) for component in zip(*zeroRef_dic)]
    
    tempt = np.array(zeroRef)
    file = "Result/Sensor_Calibration.npy"
    np.save(file,tempt)
    
    ser.close()
    print("Program ended")
    print("File saved, name:",file)