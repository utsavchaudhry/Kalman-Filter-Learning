import numpy as np

class SimpleGaussianThermometer:
    def __init__(self, mean = 0.0, std = 0.0):
        self.mean = mean
        self.std = std
        self.reading = self.read()

    def read(self):
        self.reading = np.random.normal(loc=self.mean, scale=self.std)
        return self.reading

def main():
    simple_thermometer = SimpleGaussianThermometer(72.0, 2.0)
    for i in range(100):
        print(f"{i}. {simple_thermometer.read()}")

if __name__ == "__main__":
    main()