from enum import Enum

from pyon.bus import BusHook, HookType
from pyon.model import Peripheral
from pyon.model.sensor import ISensor

# Define MPU6050 registers we interact with
class MpuRegisters(Enum):
    PWR_MGMT_1 = 0x6B
    ACCEL_XOUT_H = 0x3B # Start of 14-byte read

class MPU6050(Peripheral, ISensor):
    def __init__(self, model):
        super().__init__(model)
        self.sleep = True
        self.accel_x = 1.0   # 1g (Simulated stationary state)
        self.gyro_z = 10.0   # 10 dps

        # Initialize mock registers: Data is 16-bit (H/L)
        # Assuming +/- 2g scale (16384 LSB/g) and +/- 250 dps (131 LSB/dps)
        self.raw_accel_x = int(self.accel_x * 16384)
        self.raw_gyro_z = int(self.gyro_z * 131)

    def read(self, offset, size):
        if offset == MpuRegisters.PWR_MGMT_1.value:
            # Read PWR_MGMT_1: Return status based on mock state
            return 0x00 if not self.sleep else 0x40 # 0x40 is SLEEP bit

        if offset == MpuRegisters.ACCEL_XOUT_H.value:
            # Simulate the 14-byte data burst (Accel X/Y/Z, Temp, Gyro X/Y/Z)
            data = [
                (self.raw_accel_x >> 8) & 0xFF, self.raw_accel_x & 0xFF, # Accel X
                0x00, 0x00, # Accel Y (0)
                0x40, 0x00, # Accel Z (Simulated 0.5g for z-axis)
                0x00, 0x00, # Temp
                0x00, 0x00, # Gyro X (0)
                0x00, 0x00, # Gyro Y (0)
                (self.raw_gyro_z >> 8) & 0xFF, self.raw_gyro_z & 0xFF, # Gyro Z
            ]
            return data[:size]
            
        # Default fallback for other reads
        return [0] * size

    def write(self, offset, size, value):
        if offset == MpuRegisters.PWR_MGMT_1.value and size == 1:
            # MPU6050 init writes 0x00 (WAKEUP)
            self.sleep = (value[0] & 0x40) != 0 # Check SLEEP bit
