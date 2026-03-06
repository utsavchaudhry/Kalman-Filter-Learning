# Kalman Filter Learning Path — PhD Prep in Control Systems

> **Goal**: Build deep understanding of Kalman filtering theory and its extensions,
> preparing for PhD-level work in control systems. Hardware is used to build
> intuition, not to learn firmware.

> **Philosophy**: Understand the math deeply. Implement from scratch in Python.
> Use libraries for hardware I/O — the sensor plumbing is not the learning goal.

---

## Prerequisites Checklist

Before you start, make sure you can:
- [ ] Comfortable with Python (NumPy, Matplotlib)
- [ ] Basic linear algebra (matrix multiply, inverse, transpose, eigenvalues)
- [ ] Basic probability (mean, variance, Gaussian distributions, Bayes' rule)
- [ ] Can upload a sketch to your Arduino and read Serial output

---

## Phase 0: Probability Foundations (`00-probability-foundations/`)

### Topics to Study

1. **Gaussian distributions** — PDF, CDF, multivariate Gaussians. What does
   the covariance matrix represent geometrically? Draw 2D Gaussians with
   different covariance structures (diagonal, correlated, anti-correlated).

2. **Multiplying two Gaussians** — This IS the Kalman update step. Derive the
   formula for the resulting mean and variance when you multiply two 1D Gaussians.
   Then extend to the multivariate case.

3. **Marginalization and conditioning** — Given a joint Gaussian over [x, y],
   how do you get p(x)? How do you get p(x|y)? These operations underpin
   everything in Kalman filtering.

4. **Linear transformations of Gaussians** — If x ~ N(mu, Sigma), what is the
   distribution of Ax + b? This is the predict step.

### Exercises

- Derive on paper: multiply N(10, 4) and N(11, 2). Which measurement does the
  result trust more? Why?
- Write Python code to visualize 2D Gaussians with different covariance matrices.
  Use matplotlib contour plots.
- Derive the formula for conditioning a 2D Gaussian (this will connect to
  the Kalman update equations later).

### Resources
- 3Blue1Brown: "Bayes theorem" video
- Probabilistic Robotics, Ch. 2 (probability review)
- Bishop's "Pattern Recognition and ML", Ch. 2 (Gaussian identities)

---

## Phase 1: 1D Kalman Filter — Theory and Simulation (`01-1d-kalman-filter/`)

Implement a 1D Kalman filter with simulated data. No hardware.

### The Challenge

Simulate a temperature sensor with Gaussian noise. Implement the full
predict-update cycle. This should feel like a direct application of Phase 0.

### Key Variables
- x_hat (state estimate), P (estimate uncertainty)
- z (measurement), R (measurement noise variance)
- Q (process noise variance)
- K (Kalman gain) = P / (P + R)

### What to Implement
1. Generate synthetic noisy measurements of a constant (then time-varying) signal
2. Implement predict and update steps
3. Plot: true value, noisy measurements, filtered estimate, and uncertainty bounds (+/- 2*sqrt(P))
4. Experiment: vary R, Q, initial P. Understand the tradeoffs.

### Key Questions to Answer
- What happens to K as P converges? What does this mean physically?
- What happens if you set Q = 0? Why is this bad for a changing signal?
- What happens if R is much larger or smaller than the true noise?

### Success Criteria
- [ ] Filtered estimate converges to true value
- [ ] You can explain K, P, Q, R in your own words
- [ ] You understand the steady-state Kalman gain

---

## Phase 2: Matrix Kalman Filter (`02-matrix-kalman-filter/`)

Transition from scalars to matrices. This is the general Kalman filter.

### The Math

State: x (n x 1), Covariance: P (n x n)

**Predict:**
- x_hat = F @ x_hat + B @ u
- P = F @ P @ F.T + Q

**Update:**
- y = z - H @ x_hat          (innovation / residual)
- S = H @ P @ H.T + R         (innovation covariance)
- K = P @ H.T @ inv(S)        (Kalman gain)
- x_hat = x_hat + K @ y
- P = (I - K @ H) @ P

### The Challenge

Track a 1D object with state [position, velocity]. Simulate noisy position
measurements. Your filter should estimate both position AND velocity, even
though you only measure position.

### What to Figure Out
- What is F for a constant-velocity model with timestep dt?
- What is H if you only measure position?
- How do you set Q? (Hint: think about what "process noise" means physically
  for this system — unmodeled accelerations)
- After implementing, plot the estimated velocity. You never measured it
  directly — the filter inferred it from position changes. This is powerful.

### Deeper Questions
- What are the eigenvalues of (I - K @ H)? What do they tell you about
  convergence?
- Derive the steady-state P by solving the discrete algebraic Riccati equation
  (DARE). Compare with your simulation.
- What is the observability matrix for this system? Is [position, velocity]
  observable from position-only measurements? Why?

### Success Criteria
- [ ] Filter tracks position accurately
- [ ] Filter correctly infers velocity from position measurements
- [ ] You understand every matrix and its dimensions

---

## Phase 3: Hardware — MPU6050 Data Collection (`03-mpu6050-data/`)

Now bring in real hardware. Use a library to handle the low-level register
reading. Focus on understanding the DATA, not the firmware.

### Setup
- Use the **MPU6050 Arduino library** (by Electronic Cats or Jeff Rowberg)
  to read accel and gyro data. Don't waste time on register-level I2C.
- Stream data over Serial to Python for processing.

### What to Understand
- What physical quantities does the accelerometer measure? (Not just "acceleration")
- What does the gyroscope measure?
- Hold the sensor still and log 60 seconds of data. Plot it. Characterize the noise:
  - What is the mean and variance of each axis?
  - Is the noise truly Gaussian? (histogram it)
  - Is there correlation between axes?
  - Is the noise stationary? (plot variance over sliding windows)
- Compute the **Allan variance** of the gyroscope data. This tells you about
  different noise processes (white noise, bias instability, random walk).

### Key Observations
- Accelerometer: good for static orientation, terrible during motion (vibration)
- Gyroscope: good for tracking changes, but drifts over time (integrate bias error)
- This complementary weakness is WHY sensor fusion works.

### Deliverables
- Python script that reads Serial data and saves to CSV
- Noise characterization plots (histograms, time series, Allan variance)
- Measured R values (measurement noise covariance) for use in later phases

---

## Phase 4: 1D Tilt Estimation with Real Data (`04-tilt-filter/`)

Apply your Kalman filter to real MPU6050 data.

### The Challenge

Estimate tilt angle (pitch or roll) from accelerometer data using your
Phase 1/2 Kalman filter.

### Steps
1. Compute tilt angle from accel data (atan2). Plot it — note the noise.
2. Apply your Kalman filter. Compare raw vs filtered.
3. Tune Q and R using the noise characterization from Phase 3.

### Experiment
- Slow tilts: does the filter track?
- Fast tilts: does it lag?
- Shake the board: does the filter reject vibration noise?
- Tradeoff: what happens as you increase/decrease Q/R ratio?

---

## Phase 5: Sensor Fusion — The Full Kalman Filter (`05-sensor-fusion/`)

Fuse accelerometer AND gyroscope. This is the real payoff.

### The Challenge

State vector: x = [angle, gyro_bias]^T

- **Predict** using gyroscope (angular rate minus estimated bias) to propagate angle
- **Update** using accelerometer-derived angle to correct drift

### What to Figure Out
- Why include gyro bias in the state? (Think about what happens to gyro
  integration over time)
- What is F for this system?
- What is H?
- How does this naturally handle gyro drift?

### The Ultimate Test
1. Still: reads ~0 degrees
2. Slow tilt to 45 degrees: smooth tracking
3. Fast tilt to 90 degrees: minimal lag
4. Shake violently: stays stable
5. Hold tilted for 5 minutes: no drift

### Compare Against
- Accelerometer only (noisy, sensitive to vibration)
- Gyroscope integration only (drifts)
- Complementary filter (simpler alternative — implement this too for comparison)

---

## Phase 6: Extended Kalman Filter (`06-ekf/`)

The standard KF assumes linear dynamics and measurements. Real systems
are rarely linear.

### Theory
- Nonlinear state transition: x_k = f(x_{k-1}, u_k) + w
- Nonlinear measurement: z_k = h(x_k) + v
- EKF linearizes around current estimate using Jacobians:
  - F_k = df/dx evaluated at x_hat
  - H_k = dh/dx evaluated at x_hat

### The Challenge

The relationship between accelerometer readings and tilt angle (atan2) is
nonlinear. Implement an EKF that handles this properly instead of the linear
approximation from Phase 5.

### Exercises
1. Derive the Jacobian H for the atan2 measurement model by hand.
2. Implement the EKF. Compare against the linear KF from Phase 5.
3. When does the EKF noticeably outperform the linear KF? (Hint: large angles)

### Deeper Questions
- What are the limitations of the EKF? When does linearization break down?
- What is the Unscented Kalman Filter (UKF) and why might it be better?
- Read about the UKF sigma-point approach. How does it avoid Jacobians?

---

## Phase 7: Advanced Topics (Stretch Goals) (`07-advanced/`)

These are PhD-relevant extensions. Pick based on your interests.

### Unscented Kalman Filter (UKF)
- Implement a UKF for the same tilt estimation problem
- Compare EKF vs UKF performance and computational cost
- When does UKF shine vs EKF?

### Observability and Controllability Analysis
- For your sensor fusion system, compute the observability matrix
- Analyze: which states are observable? Under what conditions?
- Connect this to practical filter performance

### Kalman Filter as Recursive Bayesian Estimation
- Show that the KF is the exact Bayesian posterior for linear-Gaussian systems
- Implement a particle filter for the same problem — compare with KF
- When would you need a particle filter instead of KF/EKF/UKF?

### Kalman Smoother
- The filter only uses past and current data. The smoother uses future data too.
- Implement a Rauch-Tung-Striebel (RTS) smoother on logged data.
- Compare filtered vs smoothed estimates.

### System Identification
- Estimate process noise Q and measurement noise R from data (adaptive filtering)
- Implement an innovation-based adaptive estimator
- Compare hand-tuned vs adaptively estimated parameters

---

## Suggested Timeline

| Phase | Effort | Focus |
|-------|--------|-------|
| 0 | 2-3 days | Probability theory — don't rush |
| 1 | 2-3 days | 1D filter, solid foundation |
| 2 | 3-4 days | Matrix form, observability concepts |
| 3 | 1-2 days | Data collection and noise characterization |
| 4 | 2-3 days | First real-data filtering |
| 5 | 3-4 days | Full sensor fusion |
| 6 | 3-5 days | EKF theory and implementation |
| 7 | Open-ended | PhD-level extensions |

Total: ~3-5 weeks. Depth over speed.

---

## When You're Stuck

1. Re-read the relevant section of this guide
2. Work the math on paper — most bugs are math bugs
3. Print/plot intermediate values: is K reasonable? Is P converging? Is the innovation white?
4. Ask Claude for a concept explanation or hint, not for code
5. Roger Labbe's "Kalman and Bayesian Filters in Python" (free online) is excellent
