import numpy as np
import time

THERMOMETER_ERROR_STD = 2.0
PROCESS_NOISE = 0.1

class SimpleGaussianThermometer:
    def __init__(self, mean = 0.0, std = 0.0):
        self.mean = mean
        self.std = std
        self.reading = self.read()

    def update_mean(self, delta):
        self.mean += delta
        return self.mean

    def read(self):
        self.reading = np.random.normal(loc=self.mean, scale=self.std)
        return self.reading

class KF1D:
    def __init__(self, state = 0.0, state_uncertainty = 0.0, measurement_noise = 0.0, process_noise = 0.0):
        self.state = state
        self.state_uncertainty = state_uncertainty
        self.measurement_noise = measurement_noise
        self.process_noise = process_noise

    def predict(self, temperature_delta = 0.0):
        self.state += temperature_delta
        self.state_uncertainty += self.process_noise

    def update(self, measurement):
        self.kalman_gain = self.state_uncertainty / (self.state_uncertainty + self.measurement_noise)
        self.residual = measurement - self.state
        self.state += self.kalman_gain * self.residual
        self.state_uncertainty = (1.0 - self.kalman_gain) * self.state_uncertainty
        return self.state

def main():
    simple_thermometer = SimpleGaussianThermometer(72.0, THERMOMETER_ERROR_STD)
    kf1d = KF1D(simple_thermometer.read(), THERMOMETER_ERROR_STD, THERMOMETER_ERROR_STD * THERMOMETER_ERROR_STD, PROCESS_NOISE)
    while(True):
        control_command = np.random.uniform(-1.0, 1.0)
        kf1d.predict(control_command)
        current_thermometer_mean = simple_thermometer.update_mean(control_command * 0.9)
        current_best_estimate = kf1d.update(simple_thermometer.read())
        print(current_thermometer_mean, current_best_estimate)
        time.sleep(0.5)

if __name__ == "__main__":
    main()