import time
import serial
import minimalmodbus as mm
import libscrc
import numpy as np

from math import *
from scipy.io import savemat

# TODO
file = "Result/Sphere_Sensor_Data_R.mat"

class Timer:
    def __init__(self):
        self._offset_ns = time.time_ns() - time.perf_counter_ns()

    def time_ns(self):
        return self._offset_ns + time.perf_counter_ns()

timer = Timer()
sensor_calibration = True
print_data = False

def forceFromSerialMessage(serialMessage,zeroRef=[0,0,0,0,0,0]):
  """Return a list with force and torque values [Fx,Fy,Fz,Tx,Ty,Tz] correcponding to the dataArray
  
  Parameters
  ----------
  serialMessage:
    bytearray which contents the serial message send by the FT300. 
    [0x20,0x4e,LSBdata1,MSBdata2,...,LSBdata6,MSBdata6,crc1,crc2]
    Check FT300 manual for details.
  zeroRef:
    list with force and torque values [Fx,Fy,Fz,Tx,Ty,Tz] use the set the zero reference of the sensor.
  
  Return
  ------
  forceTorque:
    list with force and torque values [Fx,Fy,Fz,Tx,Ty,Tz] correcponding to the dataArray
  """
  #Initialize variable
  forceTorque=[0,0,0,0,0,0]
  
  #converte bytearray values to integer. Apply the zero offset and round at 2 decimals
  forceTorque[0]=round(int.from_bytes(serialMessage[2:4], byteorder='little', signed=True)/100-zeroRef[0],2)
  forceTorque[1]=round(int.from_bytes(serialMessage[4:6], byteorder='little', signed=True)/100-zeroRef[1],2)
  forceTorque[2]=round(int.from_bytes(serialMessage[6:8], byteorder='little', signed=True)/100-zeroRef[2],2)
  forceTorque[3]=round(int.from_bytes(serialMessage[8:10], byteorder='little', signed=True)/1000-zeroRef[3],2)
  forceTorque[4]=round(int.from_bytes(serialMessage[10:12], byteorder='little', signed=True)/1000-zeroRef[4],2)
  forceTorque[5]=round(int.from_bytes(serialMessage[12:14], byteorder='little', signed=True)/1000-zeroRef[5],2)
  
  return forceTorque

def crcCheck(serialMessage):
  """Check if the serial message have a valid CRC.
  
  Parameters
  -----------
  serialMessage:
    bytearray which contents the serial message send by the FT300. 
    [0x20,0x4e,LSBdata1,MSBdata2,...,LSBdata6,MSBdata6,crc1,crc2]
    Check FT300 manual for details.
    
  Return
  ------
  checkResult:
    bool, return True if the message have a valid CRC and False if not.
  """
  checkResult = False
  
  #CRC from serial message
  crc = int.from_bytes(serialMessage[14:16], byteorder='little', signed=False)
  #calculated CRC
  crcCalc = libscrc.modbus(serialMessage[0:14])
  
  if crc == crcCalc:
    checkResult = True
  
  return checkResult

#Communication setup
BAUDRATE=19200
BYTESIZE=8
PARITY="N"
STOPBITS=1
TIMEOUT=1

PORTNAME="COM3"
SLAVEADDRESS=9


# Main program
if __name__ == '__main__':
  try:

    # Desactivate streaming mode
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
  

    # Activate streaming mode
    mm.BAUDRATE=BAUDRATE
    mm.BYTESIZE=BYTESIZE
    mm.PARITY=PARITY
    mm.STOPBITS=STOPBITS
    mm.TIMEOUT=TIMEOUT

    # Create FT300 object
    ft300=mm.Instrument(PORTNAME, slaveaddress=SLAVEADDRESS)
    ft300.close_port_after_each_call=True

    # Write 0x0200 in 410 register to start streaming
    registers=ft300.write_register(410,0x0200)
    del ft300
    
    
    # Open serial connection
    ser=serial.Serial(port=PORTNAME, baudrate=BAUDRATE, bytesize=BYTESIZE, parity=PARITY, stopbits=STOPBITS, timeout=TIMEOUT)
    startTime=time.time()
    
    #Bytes use to itendify the beginning of the serial message
    STARTBYTES = bytes([0x20,0x4e])
    
    #Read serial buffer until founding the bytes [0x20,0x4e]
    #First serial reading.
    #This message in uncomplete in most cases so it is ignored.
    data = ser.read_until(STARTBYTES)
    
    #Second serial reading.
    #This message is use to make the zero of the sensor.
    data = ser.read_until(STARTBYTES)

    #convert from byte to bytearray
    dataArray = bytearray(data)

    #Delete the end bytes [0x20,0x4e] and place it at the beginning of the bytearray
    dataArray = STARTBYTES+dataArray[:-2]

    #Check if the serial message have a valid CRC
    if crcCheck(dataArray) is False:
      raise Exception("CRC ERROR: Serial message and the CRC does not match")
    
    #Save sensor value force and torue value in a variable which will be use as a zero reference
    #The FT300 is suppose to be at rest when starting this program.
    if sensor_calibration:
      zeroRef = forceFromSerialMessage(dataArray)
    else:
      zeroRef = np.load('Result/Sensor_Calibration.npy').tolist()
    
    # Program variables
    nbrMessages = 0               # Number of received messages
    frequency = 0                 # Data rate frequency in Hz
    
    lists = [[] for _ in range(7)]

    # Read serial message
    print("Record start!")
    print("Saved file path:",file)

    while True:
      crc = 1
      data = ser.read_until(STARTBYTES)
      timetemp = timer.time_ns()
      dataArray = bytearray(data)
      dataArray = STARTBYTES+dataArray[:-2]
      forceTorque=forceFromSerialMessage(dataArray,zeroRef)

      # CRC validation
      if crcCheck(dataArray) is False:
        print("CRC ERROR: Serial message and the CRC does not match")
        crc = 0
      
      # Frequency
      nbrMessages+=1
      elapsedTime=time.time()-startTime
      frequency=round(nbrMessages/elapsedTime)
      
      # Data printing
      if print_data:
        print("F: ",frequency,"Hz - force Vector : ",forceTorque)
      
      # Data record
      if crc:
        for i in range(6):
          lists[i].append(forceTorque[i])
        lists[6].append(timetemp)

  except KeyboardInterrupt:
    FTsensor = {"Fx":lists[0],"Fy":lists[1],"Fz":lists[2],"Tx":lists[3],"Ty":lists[4],"Tz":lists[5],"Time":lists[6]}
    savemat(file, FTsensor)
    
    ser.close()

    print("Program ended")
    print("File saved, name:",file)
    pass