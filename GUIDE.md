# Kalman Filter Learning Path — MPU6050 + Arduino

> **Philosophy**: This guide teaches you *how to think*, not *what to type*.
> Every section gives you the concepts, the math, and pointers — then YOU implement it.
> Getting stuck is part of learning. Struggle before asking for help.

---

## Prerequisites Checklist

Before you start, make sure you can:
- [ ] Wire the MPU6050 to your Arduino (I2C: SDA, SCL, VCC, GND)
- [ ] Upload a basic blink sketch to your Arduino
- [ ] Open the Serial Monitor / Serial Plotter
- [ ] Basic comfort with C/C++ (variables, loops, functions, arrays)

If you're rusty on any of these, get them sorted first. The filter stuff will be
hard enough without fighting your toolchain.

---

## Phase 0: Math Foundations (`00-math-foundations/`)

You do NOT need to be a math wizard. But you need to understand these concepts
intuitively before touching any code.

### Topics to Study

1. **Mean and Variance** — What do they represent physically? If your sensor
   reads [10.2, 9.8, 10.1, 10.3, 9.9], what's the mean? What does the variance
   tell you about sensor quality?

2. **Gaussian (Normal) Distribution** — Why do we model sensor noise as Gaussian?
   Draw one by hand. What do the parameters (μ, σ²) control?

3. **Multiplying two Gaussians** — This is the CORE of the Kalman update step.
   If you have two Gaussian estimates of the same quantity, how do you combine
   them? Work out the formula for the resulting μ and σ². This is not optional.

4. **State and Measurement** — What's the difference between a "state" (the true
   value you want to know) and a "measurement" (the noisy reading you get)?

### Exercises

- Write down (on paper!) what happens when you multiply N(10, 4) and N(11, 2).
  What's the resulting Gaussian? Which measurement did the result trust more? Why?
- Sketch 3 Gaussians with the same mean but different variances. What does a
  narrow Gaussian mean in sensor terms?

### Resources
- 3Blue1Brown: "Bayes theorem" video (builds geometric intuition)
- Kalman filter chapter from "Probabilistic Robotics" by Thrun (Ch. 3)
- bzarg.com/p/how-a-kalman-filter-works-in-pictures/ (excellent visual intro)

---

## Phase 1: 1D Kalman Filter in Pure Math (`01-1d-kalman-filter/`)

Implement a 1D Kalman filter **without any hardware**. Use fake/simulated data.

### The Challenge

Simulate a sensor that measures a constant temperature (say, 72°F) with Gaussian
noise (σ = 2°F). Generate 100 fake readings. Then write a 1D Kalman filter to
estimate the true temperature from these noisy readings.

### What You Need to Figure Out

A 1D Kalman filter has only a few variables:
- **x̂** (state estimate) — your current best guess
- **P** (estimate uncertainty) — how confident you are in your guess
- **z** (measurement) — the new sensor reading
- **R** (measurement noise) — how noisy your sensor is
- **Q** (process noise) — how much the true value might change between readings

The filter repeats two steps:
1. **Predict**: How does your estimate change before the next measurement?
2. **Update**: How do you incorporate the new measurement?

### Hints (only read if stuck for 30+ min)

<details>
<summary>Hint 1: The predict step for a constant value</summary>
If the thing you're measuring doesn't change, the predict step is trivial.
x̂ stays the same. P grows by Q (because you're less certain over time).
</details>

<details>
<summary>Hint 2: The update step</summary>
Remember multiplying two Gaussians from Phase 0? The update step IS that.
You're combining your prediction (x̂, P) with the measurement (z, R).
</details>

<details>
<summary>Hint 3: The Kalman Gain</summary>
K = P / (P + R). Think about what happens when P >> R vs P << R.
What does the filter "trust" more in each case?
</details>

### Implementation

- Language: C/C++ (to match Arduino later) or Python (for easier plotting)
- Plot your results: raw noisy data vs. filtered estimate vs. true value
- Experiment: What happens when you change R? Q? Initial P?

### Success Criteria
- [ ] Your filtered estimate converges to ~72°F
- [ ] The filtered line is much smoother than the raw readings
- [ ] You can explain IN YOUR OWN WORDS what K, P, Q, and R represent

---

## Phase 2: Read Raw MPU6050 Data (`02-mpu6050-raw-data/`)

Now bring in real hardware. No filtering yet — just read and understand raw data.

### The Challenge

Wire your MPU6050 to the Arduino and read:
- Raw accelerometer values (ax, ay, az)
- Raw gyroscope values (gx, gy, gz)

### What You Need to Figure Out

- How does I2C communication work at a high level?
- What registers on the MPU6050 hold the accelerometer/gyro data?
- What are the units? How do you convert raw 16-bit integers to physical units
  (g's for accel, °/s for gyro)?
- What is the "sensitivity" setting (±2g, ±4g, etc.) and how does it affect
  your conversion?

### Exercises

1. Print raw accel values to Serial. Lay the MPU6050 flat. What values do you
   see on each axis? Why? (Think about gravity.)
2. Tilt the board slowly by hand. Watch the values change. Which axis responds
   to which tilt direction?
3. Now do the same with gyro values. What do you see when the board is still?
   What about when rotating?
4. **Critical observation**: Hold the board still for 60 seconds and log gyro data.
   Plot it. Do you notice anything happening over time? This is called **gyro drift**
   and it's the entire reason we need a Kalman filter.

### Key Concept: Complementary Strengths

Write down answers to these questions before moving on:
- What is the accelerometer GOOD at? What is it BAD at?
- What is the gyroscope GOOD at? What is it BAD at?
- Why would combining them give you something better than either alone?

### Library Policy
- You MAY use the Wire library (I2C is not the learning goal here)
- Do NOT use MPU6050 helper libraries yet — read the registers yourself
  using the datasheet. This builds understanding.
- The MPU6050 register map datasheet is your best friend here.

---

## Phase 3: 1D Kalman Filter for Tilt Angle (`03-1d-tilt-filter/`)

Combine Phase 1 (your filter) with Phase 2 (real sensor data).

### The Challenge

Estimate the **tilt angle** (pitch OR roll — pick one) of your MPU6050 using
a 1D Kalman filter that fuses the accelerometer reading.

### What You Need to Figure Out

- How do you calculate tilt angle from accelerometer data? (Hint: `atan2`)
- What is your state? (The angle)
- What is your measurement? (The angle derived from accelerometer)
- What should R be? (How noisy is your accelerometer-derived angle?)
- What should Q be? (How fast does the true angle change?)

### Steps

1. First, calculate tilt angle from raw accel data and plot it. Shake the board —
   see how noisy it gets?
2. Apply your 1D Kalman filter from Phase 1 to this angle data.
3. Compare: raw angle vs. filtered angle on the Serial Plotter.

### Experiment

- Move the board slowly — does the filter track well?
- Move it fast — does it lag behind?
- Tune Q and R. What's the tradeoff?

### Limitation to Notice

This filter only uses the accelerometer. It doesn't use the gyro at all yet.
Think about what you're missing and why the gyro would help.

---

## Phase 4: 2D Kalman Filter — The Real Deal (`04-2d-kalman-filter/`)

This is where it gets serious. You're going from scalars to matrices.

### The Challenge

Implement a 2D (or multi-dimensional) Kalman filter that tracks angle AND
angular velocity as a state vector: **x = [angle, angular_rate]ᵀ**

### New Math You Need

- Matrix multiplication (2x2 is all you need for now)
- Matrix inverse (2x2 has a simple closed-form formula)
- Matrix transpose
- The matrix form of the Kalman equations:
  - Predict: x̂ = F·x̂,  P = F·P·Fᵀ + Q
  - Update: K = P·Hᵀ·(H·P·Hᵀ + R)⁻¹,  x̂ = x̂ + K·(z - H·x̂),  P = (I - K·H)·P

### What You Need to Figure Out

- What is your state transition matrix **F**? (How does angle relate to angular
  rate over a time step dt?)
- What is your measurement matrix **H**? (What does the accelerometer actually
  measure relative to your state?)
- How do you set up **Q** (process noise) and **R** (measurement noise) as matrices?

### Hints (only if stuck 1+ hours)

<details>
<summary>Hint: State transition</summary>
angle_new = angle_old + angular_rate × dt. This gives you F.
</details>

<details>
<summary>Hint: Implementation on Arduino</summary>
You don't need a matrix library. For 2x2, just use plain variables or small
arrays. A 2x2 matrix inverse has a simple formula involving the determinant.
</details>

### Success Criteria
- [ ] Your filter estimates both angle and angular velocity
- [ ] It handles fast motion better than the Phase 3 filter
- [ ] You understand every line of your implementation

---

## Phase 5: Full Sensor Fusion (`05-sensor-fusion/`)

Now use BOTH the accelerometer AND gyroscope together.

### The Challenge

Modify your Phase 4 filter so that:
- The **predict** step uses the gyroscope (angular rate) to predict the next angle
- The **update** step uses the accelerometer to correct drift

This is true sensor fusion — each sensor compensates for the other's weakness.

### What You Need to Figure Out

- How do you incorporate gyro data into the predict step?
- The gyro gives you angular rate directly — how does this relate to your state?
- Compare your fused result against: accel-only, gyro-only, and your Phase 3 filter.

### The Ultimate Test

1. Hold the board still — it should read ~0° (or whatever your reference is)
2. Tilt slowly to 45° — should track smoothly
3. Tilt fast to 90° — should track without much lag
4. Shake it violently — should stay relatively stable (accel goes crazy but
   the filter shouldn't)
5. Leave it tilted for 5 minutes — should NOT drift (this is where gyro-only fails)

### Bonus
- Implement for both pitch AND roll simultaneously
- Add a servo that physically mirrors the board's tilt angle — very satisfying!

---

## Phase 6: Extended Kalman Filter (Stretch Goal) (`06-extended-kalman-filter/`)

The standard Kalman filter assumes linear systems. The relationship between
accelerometer readings and tilt angle (involving atan2) is nonlinear.

### The Challenge

Implement an Extended Kalman Filter (EKF) that handles the nonlinearity properly
instead of the linear approximation you've been using.

### What's Different

- Instead of constant matrices F and H, you compute **Jacobians** at each step
- The Jacobian is the matrix of partial derivatives — it linearizes the nonlinear
  function around your current estimate

### This Phase is Optional But Rewarding

If you get here, you'll understand why EKFs are used in almost every real-world
robotics application (drones, self-driving cars, rockets).

---

## General Tips

- **Use the Serial Plotter** liberally. Seeing data is understanding data.
- **Log data to SD card or Serial** for post-processing in Python. Arduino
  Serial Plotter is limited.
- **Timestamp everything**. dt matters in the predict step.
- **Start with the board on a flat table**. Get your filter working for the
  trivial case before adding motion.
- **Don't tune parameters blindly**. Understand what each one MEANS physically,
  then set it based on reasoning. Tune from there.

## Suggested Timeline

| Phase | Estimated Effort | Notes |
|-------|-----------------|-------|
| 0 | 2-3 days | Don't rush the math. It pays off. |
| 1 | 2-3 days | Get this rock solid before touching hardware |
| 2 | 1-2 days | Mostly wiring + datasheet reading |
| 3 | 2-3 days | First taste of real filtering |
| 4 | 3-5 days | The matrix math takes time to click |
| 5 | 2-3 days | The payoff — real sensor fusion |
| 6 | 3-5 days | Stretch goal, optional |

Total: ~2-4 weeks depending on your pace. No rush.

---

## When You're Stuck

1. Re-read the relevant section of this guide
2. Draw the problem on paper
3. Print intermediate values — is the Kalman gain reasonable? Is P converging?
4. Ask Claude for a **hint or concept explanation**, not for code
5. The bzarg.com visual guide is excellent for re-grounding your intuition
