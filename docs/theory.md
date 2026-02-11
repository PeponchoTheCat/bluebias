# BlueBias – Mathematical Foundations of Guitar Overdrive Modeling

## Abstract

This document presents the **mathematical and signal–theoretic foundations** underlying the DSP models used in the *BlueBias* project.
The focus is on **nonlinear audio systems for guitar overdrive**, with particular attention to:

* discrete-time signal representation;
* block-based processing;
* linear time-invariant (LTI) filtering;
* nonlinear waveshaping;
* harmonic generation and asymmetry;
* stability and aliasing considerations.

The goal is to provide a **rigorous but implementation-oriented** theoretical framework that maps directly to practical software realizations.

---

## 1. Discrete-Time Audio Signals

### 1.1 Sampling

An analog audio signal $( x(t) )$ is sampled uniformly in time with sampling period $( T_s = 1/f_s )$, producing a discrete-time signal:

$$
x[n] = x(nT_s), \quad n \in \mathbb{Z}
$$

where $( f_s )$ is the sampling frequency (e.g. 44.1 kHz or 48 kHz).

In software, a finite-length signal is represented as a vector:

$$
\mathbf{x} = { x[0], x[1], \dots, x[N-1] }
$$

---

### 1.2 Block-Based Processing

For real-time or quasi–real-time systems, processing is performed on **blocks** of length ( B ):

$$
\mathbf{x}_k = { x[kB], \dots, x[kB + B - 1] }
$$

Each DSP module implements a transformation:

$$
\mathbf{y}_k = \mathcal{F}(\mathbf{x}*k, \boldsymbol{\theta}, \mathbf{s}*{k-1})
$$

where:

* $( \boldsymbol{\theta} )$ are static parameters (gain, tone, etc.);
* $( \mathbf{s}_{k-1} )$ is the internal state carried across blocks.

---

## 2. Linear Time-Invariant Filtering

### 2.1 Difference Equation Formalism

A discrete-time LTI filter is described by a linear difference equation:

$$
y[n] = \sum_{i=0}^{M} b_i x[n-i] - \sum_{j=1}^{N} a_j y[n-j]
$$

* FIR filters: ( a_j = 0 )
* IIR filters: feedback terms present

---

### 2.2 One-Pole Low-Pass Filter

The one-pole low-pass filter used for anti-harsh filtering is defined as:

$$
y[n] = (1 - \alpha)x[n] + \alpha y[n-1], \quad 0 < \alpha < 1
$$

This corresponds to a transfer function:

$$
H(z) = \frac{1 - \alpha}{1 - \alpha z^{-1}}
$$

The pole at ( z = \alpha ) guarantees stability for (|\alpha| < 1).

---

### 2.3 One-Pole High-Pass Filter

A gentle high-pass filter can be derived as:

$$
y[n] = x[n] - x[n-1] + \alpha y[n-1]
$$

with transfer function:

$$
H(z) = \frac{1 - z^{-1}}{1 - \alpha z^{-1}}
$$

This structure preserves low-frequency content while preventing excessive DC buildup in nonlinear stages.

---

## 3. Nonlinear Systems and Waveshaping

### 3.1 Memoryless Nonlinearities

A memoryless nonlinear system is defined pointwise:

$$
y[n] = f(x[n])
$$

Such systems are **time-variant in the frequency domain**, generating new spectral components.

---

### 3.2 Hard Clipping

Hard clipping is defined as:

$$
f(x) = \begin{cases}
T & x > T \
x & |x| \le T \
-T & x < -T
\end{cases}
$$

This nonlinearity introduces strong high-order harmonics and is highly prone to aliasing.

---

### 3.3 Soft Clipping via Smooth Functions

A commonly used smooth approximation is the hyperbolic tangent:

$$
f(x) = \tanh(gx)
$$

where ( g ) controls the slope and saturation behavior.

Properties:

* continuously differentiable;
* bounded output;
* closer to analog saturation characteristics.

---

## 4. Asymmetric Nonlinearities

### 4.1 Motivation

Real analog overdrive circuits (e.g. diode or transistor stages) often exhibit **asymmetric transfer curves**, leading to the generation of **even harmonics**, which are perceived as more musical.

---

### 4.2 Piecewise Asymmetric Soft Clipping

An asymmetric waveshaper is defined as:

$$
f(x) = \begin{cases}
\tanh(g_p x), & x \ge 0 \
\tanh(g_n x), & x < 0
\end{cases}
$$

with ( g_p \neq g_n ).

The asymmetry can be quantified by:

$$
\Delta g = g_p - g_n
$$

Larger values of (|\Delta g|) increase even-harmonic content.

---

## 5. Gain Staging and Headroom

### 5.1 Pre-Gain

Before nonlinear processing, the signal is amplified:

$$
x_g[n] = G \cdot x[n]
$$

The gain ( G ) determines:

* onset of saturation;
* dynamic sensitivity;
* effective headroom.

---

### 5.2 Output Scaling

After nonlinear processing, the output is scaled:

$$
y_o[n] = L \cdot y[n]
$$

This separates **distortion amount** from **output loudness**, a key requirement for musical usability.

---

## 6. Harmonic Generation Analysis

For a nonlinear function ( f(x) ), a sinusoidal input:

$$
x(t) = A \sin(\omega t)
$$

produces an output that can be expressed as a Fourier series:

$$
y(t) = \sum_{k=1}^{\infty} c_k \sin(k\omega t + \phi_k)
$$

* symmetric nonlinearities → odd harmonics only;
* asymmetric nonlinearities → both odd and even harmonics.

This explains the perceptual difference between Tube Screamer–style and BD-2–style overdrives.

---

## 7. Aliasing Considerations

### 7.1 Nonlinear Aliasing

Nonlinear processing generates harmonics above the Nyquist frequency:

$$
f_N = \frac{f_s}{2}
$$

which fold back into the audible band as aliasing.

---

### 7.2 Oversampling Principle

To mitigate aliasing:

1. Upsample by factor ( K )
2. Apply nonlinear processing
3. Low-pass filter
4. Downsample

Mathematically:

$$
y[n] = \downarrow_K \left( h_{LP} * f\left( \uparrow_K x[n] \right) \right)
$$

---

## 8. System-Level Model

The complete overdrive model can be expressed as:

$$
y[n] = L \cdot T \left( H_{LP} \left( f \left( G \cdot H_{HP}(x[n]) \right) \right) \right)
$$

where:

* ( H_{HP} ): pre high-pass filter
* ( G ): drive gain
* ( f ): asymmetric nonlinearity
* ( H_{LP} ): post low-pass filter
* ( T ): tone shaping
* ( L ): output level

---

## 9. Scope and Limitations

This theoretical framework:

* prioritizes **numerical stability**;
* avoids implicit equation solving;
* is suitable for real-time implementation.

It does **not** include:

* full circuit-level modeling;
* thermal noise modeling;
* component tolerance analysis.

---

## References

1. Zölzer, U. *DAFX – Digital Audio Effects*
2. Zavalishin, V. *The Art of VA Filter Design*
3. Stilson, T., Smith, J.O. *Alias-Free Digital Synthesis of Classic Analog Waveforms*
4. Yeh, D.T. *Digital Implementation of Musical Distortion Circuits*

---

*BlueBias — where nonlinear math meets musical expression.*
