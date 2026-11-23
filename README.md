# symulacja_crt
Projekt na przedmiot FO.

### Co trzeba zrobić

- klasa "particle," modeled as a single point with an electrical charge and a given mass. We can assume mass is based on charge, charge / q_electron * m_electron = mass
- class "force," alias for 3d vector 

1. heated filament + cathode -> thermionic emission of electrons (need to calc exit speed of these?)

electrons here will have their acceleration/starting speed determined by the generated potential difference

$$v_0 = \sqrt{\frac{2 e V_a}{m_e}}$$

2. focusing, accelerating anodes? deflection plates?

compute Lorentz Force exerted on electrons
$$\mathbf{F} = q(\mathbf{E} + \mathbf{v} \times \mathbf{B})$$

need to compute electrostatic field $E$ between the deflection plates as well as magnetic deflection from magnetic field $B$ from the yoke coils ???

this force is applied at each time step $t$

start off by assuming that movement is non-relativistic 