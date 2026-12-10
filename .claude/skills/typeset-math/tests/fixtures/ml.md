---
title: typeset-math fixture
---

# Loss functions

Cross-entropy over $C$ classes: $\mathcal{L}_{\text{CE}} = -\sum_{i=1}^{C} y_i \log \hat{y}_i$, with $\hat{y} = \operatorname{softmax}(z)$.

$$
D_{\mathrm{KL}}(P \,\Vert\, Q) = \mathbb{E}_{x \sim P}\!\left[\log \frac{P(x)}{Q(x)}\right]
$$

$$
\operatorname{Attention}(Q,K,V) = \operatorname{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V
$$

## Adam

$$
\begin{aligned}
m_t &= \beta_1 m_{t-1} + (1-\beta_1)\, g_t \\
v_t &= \beta_2 v_{t-1} + (1-\beta_2)\, g_t^2 \\
\theta_t &= \theta_{t-1} - \eta \, \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}
\end{aligned} \tag{1}
$$

$$
\operatorname{ReLU}(x) = \begin{cases} x & x > 0 \\ 0 & \text{otherwise} \end{cases}
\qquad
W = \begin{pmatrix} w_{11} & w_{12} \\ w_{21} & w_{22} \end{pmatrix}
$$

Regularized objective: $\min_\theta \frac{1}{N}\sum_{n=1}^{N} \ell(f_\theta(x_n), y_n) + \lambda \lVert \theta \rVert_2^2$.

Plain dollars are not math: the GPU costs $5 and $10 per hour.

```python
loss = "$x^2$"  # code is never typeset
```
