# Sizing of the shared DC motor (MOTOR.md): 2-pole shunt-wound, slotted laminated armature, salient field poles on a steel frame.
# Hand formulas only; every input marked ASSUMED is a guess to be checked. Run: python tools/motor_size.py
import math

MU0 = 4e-7*math.pi
RHO = 1.72e-8*1.25          # copper at 75 C, ohm m
ALPHA = 0.7                 # pole arc fraction
B_AY, KFE = 1.3, 0.9        # armature yoke flux density T (ASSUMED), lamination stacking factor
B_Y = 1.2                   # stator yoke T (ASSUMED)
CARTER = 1.25               # gap factor, slotted armature (ASSUMED)
IRON_MMF = 0.35             # iron mmf as a share of the gap mmf (ASSUMED, tooth, yokes, poles at about 1.2 to 1.5 T)
FILL_A, FILL_F = 0.33, 0.45 # copper fill of armature slots (liners, round fine wire) and field coil sections (ASSUMED)

def design(P, rpm, V, D, L, B=0.5, g=0.35, S=12, Jf=3.5, frame_max=75.0, show=False):
    """P shaft watts, rpm, V supply; D armature diameter mm, L stack length mm. Returns dict or None if the armature slots cannot hold the winding."""
    n = rpm/60.0; w = 2*math.pi*n; T = P/w
    R = D/2
    phi = B*ALPHA*(math.pi*D/2*1e-3)*(L*1e-3)                     # Wb per pole
    p_fr = 0.06*P + 0.5 + 0.0003*rpm                               # core, friction, brush friction W (ASSUMED)
    E = V-2.0                                                      # first guess; brush drop 2 V
    for _ in range(30):
        Ia = (P+p_fr)/E
        Z = E/(phi*n)                                           # conductors, 2 poles 2 paths
        # slots
        d_sh = max(8.0, 0.28*D)
        t_ay = (phi/2)/(B_AY*(L*1e-3)*KFE)*1e3
        r_i = d_sh/2+max(t_ay, 2.0)
        A_av = 0.5*math.pi*((R-1.0)**2-r_i**2)
        if R-1.0-r_i < 3.0:
            return None
        Jreq = Z*Ia/2/(FILL_A*A_av)                                # A/mm2 so that Z conductors of Ia/2 fill the slots to FILL_A
        a_cu = Ia/2/Jreq
        lc = L+math.pi*(D-(R-1-r_i))/2                             # mm per conductor, with the end connections
        Ra = Z*lc*1e-3*RHO/(4*a_cu*1e-6)
        E2 = V-2.0-Ia*Ra
        if E2 < 0.5*V:
            return None
        if abs(E2-E) < 1e-4:
            break
        E = 0.5*(E+E2)
    p_cua = Ia**2*Ra
    # field
    g_eff = CARTER*g*1e-3
    nig = 2*B*g_eff/MU0
    ni_p = nig*(1+IRON_MMF)/2                                      # ampere-turns per pole
    win = ni_p/Jf/FILL_F                                           # winding section per coil side, mm2
    a_f = 2*RHO*(2*(10+L)*1e-3+0.06)*ni_p/V*1e6                    # mm2 from R_f = V/I_f, mean turn about 2(10+L)+60 mm
    I_f = Jf*a_f; Np = ni_p/I_f; p_f = V*I_f
    t_sh = 2.5
    t_y = (phi/2)/(B_Y*(L*1e-3)*KFE)*1e3
    h_p = frame_max/2-R-g-t_sh-t_y
    if h_p < 4.0:
        return None
    b_f = win/h_p
    end_a = 0.3*math.pi*(D-(R-1-r_i))/2
    L_tot = L+2*max(b_f, end_a)+16.0
    D_fr = 2*(R+g+t_sh+h_p+t_y)
    P_in = V*Ia+p_f
    loss = P_in-P
    res = dict(D=D, L=L, phi=phi*1e6, E=E, Ia=Ia, Z=Z, Jreq=Jreq, d_cu=math.sqrt(4*a_cu/math.pi), Ra=Ra, p_cua=p_cua,
               p_f=p_f, I_f=I_f, Np=Np, d_f=math.sqrt(4*a_f/math.pi), win=win, h_p=h_p, b_f=b_f, t_y=t_y, t_ay=t_ay, r_i=r_i,
               L_tot=L_tot, D_fr=D_fr, P_in=P_in, eff=P/P_in, loss=loss, T=T, fill=Z*a_cu/A_av, bars=S, per_coil=Z/2/S,
               volt_bar=V*2/S, Tcheck=Z*phi*Ia/(2*math.pi), a_cu=a_cu, lc=lc, a_f=a_f, d_sh=d_sh, g=g)
    return res

def mass(r):
    D, L, Dfr, ty, hp, bf = r["D"], r["L"], r["D_fr"], r["t_y"], r["h_p"], r["b_f"]
    yoke = math.pi/4*(Dfr**2-(Dfr-2*ty)**2)*(L+2*bf)
    wp = r["phi"]*1e-6/(1.4*L*1e-3*KFE)*1e3
    poles = 2*(wp*L*hp+0.7*math.pi*D/2*L*2.5)
    plates = 2*math.pi/4*Dfr**2*3*0.6
    arm = math.pi/4*(D**2-r["d_sh"]**2)*L*0.75+math.pi/4*r["d_sh"]**2*(r["L_tot"]-8)
    fe = (yoke+poles+plates+arm)*7.85e-6
    cu = (r["Z"]*r["lc"]*r["a_cu"]+2*r["Np"]*(2*(10+L)+60)*r["a_f"])*8.9e-6
    return fe+cu+0.08                    # commutator, brush gear, bushes

def best(P, rpm, V, Dlist, Llist, **kw):
    out = []
    for D in Dlist:
        for L in Llist:
            r = design(P, rpm, V, D, L, **kw)
            if r and r["Jreq"] <= 8.0 and r["eff"] > 0.35:
                out.append(r)
    out.sort(key=lambda r: r["L_tot"])
    return out

def show(r, V):
    print(f"  armature D{r['D']:.0f} x {r['L']:.0f}: flux {r['phi']:.0f} uWb per pole, E {r['E']:.1f} V, Ia {r['Ia']:.2f} A, Z {r['Z']:.0f} conductors "
          f"({r['per_coil']:.0f} per slot side) of d{r['d_cu']:.2f} bare (J {r['Jreq']:.1f} A/mm2, slot fill {r['fill']:.2f}), Ra {r['Ra']:.1f} ohm, copper loss {r['p_cua']:.1f} W")
    print(f"  field: {r['Np']:.0f} turns per pole of d{r['d_f']:.2f}, {r['I_f']*1e3:.0f} mA, {r['p_f']:.1f} W; window {r['win']:.0f} mm2 per side ({r['h_p']:.1f} x {r['b_f']:.1f})")
    print(f"  mass about {mass(r):.2f} kg")
    print(f"  frame D{r['D_fr']:.0f} (yoke {r['t_y']:.1f}), length with plates and commutator {r['L_tot']:.0f}; input {r['P_in']:.0f} W, losses {r['loss']:.0f} W, efficiency {r['eff']:.2f}; "
          f"torque {r['T']*1e3:.1f} mN.m (electromagnetic torque incl. friction {r['Tcheck']*1e3:.1f}); volts per commutator bar pair {r['volt_bar']:.1f} V")

if __name__ == "__main__":
    print("MODULE MOTOR, 20 W at the shaft")
    for V, rpm, g in ((110.0, 3000, 0.35), (24.0, 3000, 0.35), (24.0, 6000, 0.35), (24.0, 6000, 0.30)):
        c = best(20.3, rpm, V, range(24, 45, 2), range(8, 41, 2), g=g, frame_max=73.0)
        print(f"V {V:.0f}, {rpm} rpm, gap {g}: {len(c)} feasible; shortest:")
        if c:
            show(c[0], V)
    print("MAIN DRIVE MOTOR 750 W, 1000 rpm, 110 V")
    c = best(750.0, 1000, 110.0, range(60, 141, 10), range(40, 161, 10), frame_max=260.0, g=0.8)
    print(f"{len(c)} feasible; shortest:")
    if c:
        show(c[0], 110.0)
