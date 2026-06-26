# 05. Gesture Mathematics

This document details the mathematical models used to extract scale-invariant and rotation-invariant features.

---

## 1. Scale Normalization (Euclidean Distance)

Because the user can move their hand close to or far from the camera, raw pixel coordinate distances are not stable. To make distances scale-invariant, we calculate a **Reference Hand Scale** ($S$):

$$S = \text{distance}(\text{Wrist}(0), \text{Middle Finger MCP}(9))$$

Using Euclidean distance in 3D:

$$d(A, B) = \sqrt{(x_A - x_B)^2 + (y_A - y_B)^2 + (z_A - z_B)^2}$$

Any distance constraint or tip-to-tip calculation is normalized by dividing by $S$:

$$d_{\text{norm}}(A, B) = \frac{d(A, B)}{S}$$

This ensures that the distance ratio remains identical whether the hand is 20cm or 2 meters away from the lens.

---

## 2. Invariant Finger State Heuristics (OPEN/CLOSED)

### Four Fingers (Index, Middle, Ring, Pinky)
Instead of comparing height ($y$-coordinates) which breaks when the hand is tilted sideways, we compare joint-to-knuckle distances:

- Let $M$ be the knuckle (MCP) joint (e.g. 5 for Index).
- Let $P$ be the middle (PIP) joint (e.g. 6 for Index).
- Let $T$ be the finger tip (e.g. 8 for Index).

A finger is classified as **OPEN** if:

$$d(M, T) > 1.15 \times d(M, P)$$

Otherwise, it is **CLOSED**. 
- *Why it works:* When a finger is straight, the tip $T$ is at its maximum distance from the knuckle $M$. When curled (fist), the tip $T$ bends back towards the palm, dropping well below the middle joint distance $d(M, P)$.

### Thumb
The thumb folds horizontally across the palm, so it lacks a standard PIP alignment.
- We check the distance between the Thumb Tip (4) and the Index Knuckle (5):

$$d_{\text{norm}}(\text{Thumb Tip}(4), \text{Index MCP}(5)) > 0.65$$

- AND the distance between Thumb Tip (4) and Thumb MCP knuckle (2) is large ($> 0.55$). If both are met, the thumb is **OPEN**.

---

## 3. Angle Calculations (Vector Dot Product)

To find joint angles (e.g. how bent a knuckle is), we use the vector dot product at vertex $B$ between vectors $\vec{BA}$ and $\vec{BC}$:

$$\vec{BA} = A - B = (x_A - x_B, y_A - y_B, z_A - z_B)$$
$$\vec{BC} = C - B = (x_C - x_B, y_C - y_B, z_C - z_B)$$

The angle $\theta$ (in degrees) is calculated via:

$$\cos(\theta) = \frac{\vec{BA} \cdot \vec{BC}}{\|\vec{BA}\| \|\vec{BC}\|}$$
$$\theta = \arccos\left(\text{clamp}\left(\cos(\theta), -1.0, 1.0\right)\right) \times \frac{180}{\pi}$$

A straight joint will yield an angle close to $180^\circ$, while a bent joint will decrease towards $90^\circ$ or less.
