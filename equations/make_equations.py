#!/usr/bin/env python3
"""Build the 'Key FRCA equations' PDF.

Usage: python3 equations/make_equations.py
Writes equations/frca-equations.html and equations/frca-equations.pdf (A4, via headless Chrome).
Edit SECTIONS below to add or correct an equation.
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def fr(a, b):
    """Stacked fraction."""
    return f'<span class="fr"><span>{a}</span><span>{b}</span></span>'


def sq(x):
    return f'√<span class="ov">{x}</span>'


# Each entry: (name, equation HTML, note HTML)
SECTIONS = [
    ("Gases and the gas laws", "#2563eb", [
        ("Boyle's law", "P<sub>1</sub>V<sub>1</sub> = P<sub>2</sub>V<sub>2</sub>",
         "Constant temperature. Used to estimate O<sub>2</sub> cylinder contents from pressure."),
        ("Charles' law", f"{fr('V', 'T')} = constant", "Constant pressure; T in kelvin."),
        ("Gay-Lussac's law (third gas law)", f"{fr('P', 'T')} = constant", "Constant volume; T in kelvin."),
        ("Ideal gas equation", "PV = nRT", "R = 8.314 J K<sup>−1</sup> mol<sup>−1</sup>. 1 mole occupies 22.4 L at STP (Avogadro)."),
        ("Dalton's law", "P<sub>total</sub> = P<sub>1</sub> + P<sub>2</sub> + … + P<sub>n</sub>",
         "Partial pressure = fractional concentration × total pressure."),
        ("Henry's law", "Dissolved gas = k × P<sub>gas</sub>",
         "At constant temperature, the amount dissolved is proportional to partial pressure."),
        ("Graham's law", f"Rate of diffusion ∝ {fr('1', sq('MW'))}", ""),
        ("Fick's law of diffusion", f"V̇<sub>gas</sub> ∝ {fr('A × (P<sub>1</sub> − P<sub>2</sub>) × solubility', 'T × ' + sq('MW'))}",
         "A = area, T = membrane thickness. Basis of diffusion hypoxia and the second gas effect."),
        ("Relative humidity", f"RH = {fr('water vapour present', 'water vapour at saturation')} × 100%",
         "Absolute humidity at 37 °C, fully saturated ≈ 44 mg/L; SVP of water at 37 °C = 6.3 kPa."),
        ("Heat energy", "Q = m × c × ΔT", "c = specific heat capacity. Latent heat: Q = m × L (no temperature change)."),
        ("Saturated vapour concentration", f"C = {fr('SVP', 'P<sub>atm</sub>')} × 100%",
         "Isoflurane: SVP ≈ 32 kPa at 20 °C, so ≈ 32% in the vaporising chamber; the splitting ratio dilutes this to the dialled concentration."),
    ]),
    ("Flow, pressure and resistance", "#0891b2", [
        ("Hagen–Poiseuille (laminar flow)", f"Q = {fr('π P r<sup>4</sup>', '8 η l')}",
         "η = viscosity, l = length. Halving the radius cuts flow 16-fold."),
        ("Turbulent flow", f"Q ∝ {sq('P / ρ')}   ·   P ∝ Q<sup>2</sup>",
         "Depends on density (ρ) rather than viscosity — why heliox helps."),
        ("Reynolds number", f"Re = {fr('ρ v d', 'η')}",
         "Laminar &lt; 2000; turbulent &gt; 4000 (transitional between). Dimensionless."),
        ("Bernoulli principle", "P + ½ρv<sup>2</sup> + ρgh = constant",
         "Velocity rises at a constriction so pressure falls: Venturi entrainment."),
        ("Law of Laplace", f"Sphere: P = {fr('2T', 'r')}   ·   Cylinder: P = {fr('T', 'r')}",
         "T = wall tension. Alveoli (surfactant), aneurysms, the dilated ventricle."),
        ("Ventricular wall stress", f"σ = {fr('P × r', '2h')}", "h = wall thickness: hypertrophy reduces wall stress."),
        ("Pressure", f"P = {fr('F', 'A')}",
         "1 atm = 101.325 kPa = 760 mmHg = 1033 cmH<sub>2</sub>O.  1 kPa = 7.5 mmHg = 10.2 cmH<sub>2</sub>O."),
    ]),
    ("Electricity and measurement", "#9333ea", [
        ("Ohm's law", "V = I × R", "Impedance (Z) is the AC equivalent of resistance."),
        ("Electrical power", "P = V × I = I<sup>2</sup>R", "Watts. Heating effect of current (diathermy)."),
        ("Charge on a capacitor", "Q = C × V", "C in farads; Q in coulombs."),
        ("Energy stored in a capacitor", "E = ½ C V<sup>2</sup>", "Defibrillator: delivered energy is less than stored (losses)."),
        ("Capacitive reactance", f"X<sub>C</sub> = {fr('1', '2π f C')}",
         "High-frequency current passes capacitors easily (diathermy, capacitive coupling)."),
        ("Inductive reactance", "X<sub>L</sub> = 2π f L", "Inductors oppose changing current; used in defibrillators to shape the pulse."),
        ("Time constant", "τ = R × C   ·   τ = V / flow   ·   τ = 1 / k",
         "Exponential: x = x<sub>0</sub>e<sup>−t/τ</sup>. t½ = 0.693 τ. 1τ = 63% complete, 3τ = 95%, 5τ &gt; 99%."),
        ("Wheatstone bridge (balanced)", f"{fr('R<sub>1</sub>', 'R<sub>2</sub>')} = {fr('R<sub>3</sub>', 'R<sub>4</sub>')}",
         "Strain-gauge pressure transducers, thermistors."),
        ("Beer–Lambert law", "A = ε × c × d   ·   I = I<sub>0</sub>e<sup>−εcd</sup>",
         "Absorbance ∝ concentration (Beer) and path length (Lambert). Pulse oximetry, IR analysers."),
        ("Doppler equation", f"Δf = {fr('2 f<sub>0</sub> v cos θ', 'c')}",
         "Accuracy falls as θ approaches 90°. c in tissue ≈ 1540 m/s."),
        ("Wave equation", "c = f × λ", "Speed = frequency × wavelength."),
        ("Natural frequency of a catheter system", f"f<sub>n</sub> ∝ {fr('r', sq('ρ × l × compliance'))}",
         "Short, wide, stiff (non-compliant) tubing raises f<sub>n</sub>; air bubbles lower it. Optimal damping D = 0.64."),
        ("Resistors in series and parallel", f"Series: R = R<sub>1</sub> + R<sub>2</sub> + …   ·   Parallel: {fr('1', 'R')} = {fr('1', 'R<sub>1</sub>')} + {fr('1', 'R<sub>2</sub>')} + …",
         "Capacitors combine the opposite way (add in parallel). Kirchhoff: current divides between parallel paths."),
        ("Decibels", f"dB = 10 log<sub>10</sub> {fr('I', 'I<sub>0</sub>')} = 20 log<sub>10</sub> {fr('P', 'P<sub>0</sub>')}",
         "Logarithmic scale for sound intensity (I) or pressure (P). +3 dB ≈ double the intensity; +10 dB = 10× the intensity."),
    ]),
    ("Respiratory physiology", "#059669", [
        ("Alveolar gas equation", f"P<sub>A</sub>O<sub>2</sub> = F<sub>i</sub>O<sub>2</sub>(P<sub>B</sub> − P<sub>H<sub>2</sub>O</sub>) − {fr('P<sub>a</sub>CO<sub>2</sub>', 'RQ')}",
         "P<sub>H<sub>2</sub>O</sub> = 6.3 kPa; RQ ≈ 0.8. Room air at sea level: 0.21 × 95 − 5.3/0.8 ≈ 13.3 kPa."),
        ("A–a gradient", "P<sub>A</sub>O<sub>2</sub> − P<sub>a</sub>O<sub>2</sub>",
         "Normal &lt; 2 kPa in the young (rises with age). Raised with V/Q mismatch, shunt, diffusion defect."),
        ("Alveolar ventilation", "V̇<sub>A</sub> = (V<sub>T</sub> − V<sub>D</sub>) × RR", ""),
        ("Alveolar ventilation and PaCO<sub>2</sub>", f"P<sub>a</sub>CO<sub>2</sub> ∝ {fr('V̇CO<sub>2</sub>', 'V̇<sub>A</sub>')}",
         "Halving alveolar ventilation doubles PaCO<sub>2</sub>."),
        ("Bohr equation (Enghoff)", f"{fr('V<sub>D</sub>', 'V<sub>T</sub>')} = {fr('P<sub>a</sub>CO<sub>2</sub> − P<sub>E</sub>CO<sub>2</sub>', 'P<sub>a</sub>CO<sub>2</sub>')}",
         "P<sub>E</sub>CO<sub>2</sub> = mixed expired. Bohr's original uses P<sub>A</sub>CO<sub>2</sub> (anatomical dead space); Enghoff gives physiological. Normal ≈ 0.3."),
        ("Shunt equation", f"{fr('Q̇<sub>s</sub>', 'Q̇<sub>t</sub>')} = {fr('C<sub>c′</sub>O<sub>2</sub> − C<sub>a</sub>O<sub>2</sub>', 'C<sub>c′</sub>O<sub>2</sub> − C<sub>v̄</sub>O<sub>2</sub>')}",
         "c′ = end-capillary, v̄ = mixed venous. Normal shunt 2–5% (bronchial, Thebesian veins)."),
        ("Oxygen content", "C<sub>a</sub>O<sub>2</sub> = (1.34 × Hb × S<sub>a</sub>O<sub>2</sub>) + (0.023 × P<sub>a</sub>O<sub>2</sub>)",
         "ml/dl; Hb in g/dl, SaO<sub>2</sub> as a fraction, PaO<sub>2</sub> in kPa (0.003 per mmHg). 1.34–1.39 = Hüfner constant. Normal ≈ 20 ml/dl."),
        ("Oxygen delivery", "DO<sub>2</sub> = CO × C<sub>a</sub>O<sub>2</sub> × 10", "ml/min (× 10 converts dl to L). Normal ≈ 1000 ml/min."),
        ("Oxygen consumption (Fick)", "V̇O<sub>2</sub> = CO × (C<sub>a</sub>O<sub>2</sub> − C<sub>v̄</sub>O<sub>2</sub>) × 10",
         "Normal ≈ 250 ml/min (3.5 ml/kg/min). Extraction ratio = V̇O<sub>2</sub>/DO<sub>2</sub> ≈ 25%."),
        ("Respiratory quotient", f"RQ = {fr('V̇CO<sub>2</sub>', 'V̇O<sub>2</sub>')}",
         "Carbohydrate 1.0, fat 0.7, protein 0.8; mixed diet ≈ 0.8."),
        ("Compliance", f"C = {fr('ΔV', 'ΔP')}   ·   {fr('1', 'C<sub>total</sub>')} = {fr('1', 'C<sub>lung</sub>')} + {fr('1', 'C<sub>chest wall</sub>')}",
         "Lung and chest wall ≈ 200 ml/cmH<sub>2</sub>O each, total ≈ 100. Specific compliance = C / FRC."),
        ("Airway resistance", f"R = {fr('ΔP', 'flow')}", "Normal ≈ 1–2 cmH<sub>2</sub>O/L/s."),
        ("Time constant of a lung unit", "τ = R × C", "Slow units (high R or C) fill and empty slowly."),
        ("Preoxygenation (nitrogen washout)", f"τ = {fr('FRC', 'V̇<sub>A</sub>')}",
         "Wash-in of O<sub>2</sub> into the FRC is exponential: 3τ = 95%. FRC 2.5 L, V̇<sub>A</sub> 4 L/min → τ ≈ 0.6 min, so about 2 min of tidal breathing."),
        ("Diffusing capacity", f"D<sub>L</sub>CO = {fr('V̇CO', 'P<sub>A</sub>CO')}",
         "CO uptake is diffusion-limited, so it measures the alveolar–capillary membrane."),
    ]),
    ("Acid–base, renal and membranes", "#ea580c", [
        ("Henderson–Hasselbalch", f"pH = pK<sub>a</sub> + log {fr('[HCO<sub>3</sub><sup>−</sup>]', '0.23 × P<sub>a</sub>CO<sub>2</sub>')}",
         "pK<sub>a</sub> = 6.1; 0.23 mmol/L/kPa (0.03 per mmHg) is CO<sub>2</sub> solubility."),
        ("Anion gap", "AG = [Na<sup>+</sup>] − ([Cl<sup>−</sup>] + [HCO<sub>3</sub><sup>−</sup>])",
         "Normal ≈ 8–12 mmol/L (≈ 12–16 if K<sup>+</sup> is included). Falls by ≈ 2.5 for each 10 g/L fall in albumin."),
        ("Strong ion difference (apparent)", "SID<sub>a</sub> = ([Na<sup>+</sup>] + [K<sup>+</sup>] + [Ca<sup>2+</sup>] + [Mg<sup>2+</sup>])   ·   − ([Cl<sup>−</sup>] + [lactate])",
         "Normal ≈ 40–42 mEq/L. Low SID → acidosis (e.g. hyperchloraemia after 0.9% saline)."),
        ("Winter's formula", "P<sub>a</sub>CO<sub>2</sub> = 1.5 × [HCO<sub>3</sub><sup>−</sup>] + 8 ± 2",
         "Expected P<sub>a</sub>CO<sub>2</sub> in mmHg: respiratory compensation for metabolic acidosis."),
        ("Calculated osmolality", "2[Na<sup>+</sup>] + [glucose] + [urea]",
         "mOsm/kg. Osmolar gap = measured − calculated; normal &lt; 10 (raised: alcohols, mannitol)."),
        ("Renal clearance", f"C = {fr('U × V', 'P')}",
         "U = urine concentration, V = urine flow, P = plasma concentration. Creatinine ≈ GFR; PAH ≈ renal plasma flow."),
        ("Filtration fraction", f"FF = {fr('GFR', 'RPF')}", "Normal ≈ 0.2. RBF = RPF / (1 − Hct)."),
        ("Free water clearance", "C<sub>H<sub>2</sub>O</sub> = V − C<sub>osm</sub>", "Positive: dilute urine; negative: concentrated."),
        ("Starling equation", "J<sub>v</sub> = K<sub>f</sub> [ (P<sub>c</sub> − P<sub>i</sub>) − σ(π<sub>c</sub> − π<sub>i</sub>) ]",
         "σ = reflection coefficient (0–1)."),
        ("Nernst equation", f"E = {fr('RT', 'zF')} ln {fr('[X]<sub>o</sub>', '[X]<sub>i</sub>')}",
         "Equilibrium potential for one ion. At 37 °C ≈ 61.5 log<sub>10</sub>([X]<sub>o</sub>/[X]<sub>i</sub>) mV for z = 1: K<sup>+</sup> (4 vs 140 mmol/L) ≈ −95 mV."),
        ("Goldman–Hodgkin–Katz equation", f"V<sub>m</sub> = {fr('RT', 'F')} ln {fr('P<sub>K</sub>[K<sup>+</sup>]<sub>o</sub> + P<sub>Na</sub>[Na<sup>+</sup>]<sub>o</sub> + P<sub>Cl</sub>[Cl<sup>−</sup>]<sub>i</sub>', 'P<sub>K</sub>[K<sup>+</sup>]<sub>i</sub> + P<sub>Na</sub>[Na<sup>+</sup>]<sub>i</sub> + P<sub>Cl</sub>[Cl<sup>−</sup>]<sub>o</sub>')}",
         "Resting membrane potential from all permeant ions, weighted by permeability (P). At rest P<sub>K</sub> dominates, so V<sub>m</sub> (≈ −70 to −90 mV) lies near E<sub>K</sub>."),
    ]),
    ("Cardiovascular", "#dc2626", [
        ("Cardiac output", "CO = HR × SV", "Cardiac index = CO / body surface area (normal 2.5–4 L/min/m<sup>2</sup>)."),
        ("Mean arterial pressure", "MAP ≈ DBP + ⅓(SBP − DBP)", "Also MAP − CVP = CO × SVR."),
        ("Systemic vascular resistance", f"SVR = {fr('(MAP − CVP) × 80', 'CO')}",
         "dyn·s·cm<sup>−5</sup>; normal ≈ 800–1200. × 80 converts Wood units to dyn·s·cm<sup>−5</sup>."),
        ("Pulmonary vascular resistance", f"PVR = {fr('(MPAP − PAOP) × 80', 'CO')}", "Normal &lt; 250 dyn·s·cm<sup>−5</sup>."),
        ("Ejection fraction", f"EF = {fr('SV', 'EDV')} = {fr('EDV − ESV', 'EDV')}", "Normal LV EF &gt; 55%."),
        ("Fick principle", f"CO = {fr('V̇O<sub>2</sub>', 'C<sub>a</sub>O<sub>2</sub> − C<sub>v̄</sub>O<sub>2</sub>')}",
         "Gold standard for cardiac output measurement."),
        ("Stewart–Hamilton (indicator dilution)", f"CO = {fr('amount of indicator', '∫ C dt')}",
         "Thermodilution: CO = V(T<sub>b</sub> − T<sub>i</sub>)K / ∫ΔT<sub>b</sub> dt. Recirculation excluded by semi-log extrapolation."),
        ("Coronary perfusion pressure", "CoPP = aortic DBP − LVEDP", "LV is perfused mainly in diastole: tachycardia shortens diastole."),
        ("Cerebral perfusion pressure", "CPP = MAP − ICP", "(or − CVP if higher). Normal ICP 5–15 mmHg."),
        ("Bazett's formula", f"QTc = {fr('QT', sq('RR'))}", "Seconds. Prolonged: &gt; 0.44 s (♂), &gt; 0.46 s (♀)."),
        ("Rate–pressure product", "RPP = HR × SBP", "Index of myocardial O<sub>2</sub> demand; ischaemia risk above ≈ 12 000."),
        ("Modified Bernoulli equation", "ΔP = 4v<sup>2</sup>",
         "Pressure gradient (mmHg) across a valve from peak Doppler velocity v (m/s). Aortic stenosis: v = 4 m/s → peak gradient 64 mmHg."),
    ]),
    ("Pharmacokinetics and pharmacodynamics", "#db2777", [
        ("Volume of distribution", f"V<sub>d</sub> = {fr('dose', 'C<sub>0</sub>')}", "C<sub>0</sub> = back-extrapolated plasma concentration at time zero."),
        ("Clearance", f"CL = V<sub>d</sub> × k   ·   CL = {fr('dose', 'AUC')}", "Volume of plasma cleared of drug per unit time."),
        ("Elimination half-life", f"t½ = {fr('0.693', 'k')} = {fr('0.693 × V<sub>d</sub>', 'CL')}", "≈ 4–5 half-lives to reach steady state or eliminate a drug."),
        ("First-order elimination", "C = C<sub>0</sub>e<sup>−kt</sup>", "Constant fraction removed per unit time."),
        ("Zero-order elimination", "C = C<sub>0</sub> − kt", "Constant amount per unit time (enzyme saturation): ethanol, phenytoin."),
        ("Two-compartment model", "C = Ae<sup>−αt</sup> + Be<sup>−βt</sup>", "α = distribution, β = elimination rate constants."),
        ("Loading dose", "LD = V<sub>d</sub> × C<sub>target</sub>", "Divide by bioavailability (F) if not given IV."),
        ("Maintenance rate", "Rate = CL × C<sub>ss</sub>", "Steady-state concentration depends on clearance, not V<sub>d</sub>."),
        ("Bioavailability", f"F = {fr('AUC<sub>oral</sub>', 'AUC<sub>IV</sub>')}", "Dose-corrected. IV = 1 by definition."),
        ("Hepatic extraction ratio", f"ER = {fr('C<sub>a</sub> − C<sub>v</sub>', 'C<sub>a</sub>')}   ·   CL<sub>H</sub> = Q<sub>H</sub> × ER",
         "High ER (&gt; 0.7, e.g. propofol, lidocaine): flow-dependent. Low ER: capacity-limited."),
        ("Henderson–Hasselbalch (drugs)", f"Acid: pK<sub>a</sub> − pH = log {fr('[HA]', '[A<sup>−</sup>]')}   ·   Base: pK<sub>a</sub> − pH = log {fr('[BH<sup>+</sup>]', '[B]')}",
         "Local anaesthetics are weak bases: pK<sub>a</sub> closer to 7.4 → more un-ionised → faster onset."),
        ("Michaelis–Menten", f"V = {fr('V<sub>max</sub> × [S]', 'K<sub>m</sub> + [S]')}", "K<sub>m</sub> = substrate concentration at ½V<sub>max</sub>."),
        ("Effect-site equilibration", "dC<sub>e</sub>/dt = k<sub>e0</sub>(C<sub>p</sub> − C<sub>e</sub>)", "t½k<sub>e0</sub> = 0.693 / k<sub>e0</sub>."),
        ("Receptor occupancy (Clark)", f"Occupancy = {fr('[D]', '[D] + K<sub>D</sub>')}", "K<sub>D</sub> = concentration giving 50% occupancy."),
        ("Hill equation", f"E = {fr('E<sub>max</sub> × C<sup>n</sup>', 'EC<sub>50</sub><sup>n</sup> + C<sup>n</sup>')}", "n = Hill coefficient (steepness)."),
        ("Therapeutic index", f"TI = {fr('LD<sub>50</sub>', 'ED<sub>50</sub>')}", "Certain safety factor = LD<sub>1</sub> / ED<sub>99</sub>."),
        ("Percentage solutions", "1% = 1 g/100 ml = 10 mg/ml",
         "1:1000 = 1 mg/ml; 1:10 000 = 100 μg/ml; 1:200 000 = 5 μg/ml (adrenaline)."),
        ("Infusion rate", f"μg/kg/min = {fr('rate × conc × 1000', '60 × weight')}", "Rate in ml/h, concentration in mg/ml, weight in kg."),
        ("Approach to steady state", "Fraction of C<sub>ss</sub> = 1 − (½)<sup>n</sup>",
         "n = number of half-lives of a constant infusion: 3 → 88%, 4 → 94%, 5 → 97%. A loading dose avoids the wait."),
        ("Ideal and adjusted body weight", "IBW (Devine) = 50 (♂) or 45.5 (♀) + 0.91 × (height cm − 152.4)   ·   ABW = IBW + 0.4 × (TBW − IBW)",
         "kg. TBW = total body weight. Dose lipophilic drugs (e.g. propofol infusion) on adjusted weight, non-depolarising NMBDs on ideal or lean weight; suxamethonium on total body weight."),
    ]),
    ("Statistics", "#475569", [
        ("Standard deviation", f"SD = <span class=\"rt\">√</span>{fr('Σ(x − x̄)<sup>2</sup>', 'n − 1')}", "Variance = SD<sup>2</sup>. Coefficient of variation = SD / mean."),
        ("Standard error of the mean", f"SEM = {fr('SD', sq('n'))}", "95% CI = mean ± 1.96 × SEM."),
        ("z score", f"z = {fr('x − μ', 'σ')}", "±1 SD = 68%, ±1.96 SD = 95%, ±2.58 SD = 99% (normal distribution)."),
        ("Sensitivity / specificity", f"Sens = {fr('TP', 'TP + FN')}   ·   Spec = {fr('TN', 'TN + FP')}", "Properties of the test; independent of prevalence."),
        ("Predictive values", f"PPV = {fr('TP', 'TP + FP')}   ·   NPV = {fr('TN', 'TN + FN')}", "Depend on prevalence."),
        ("Likelihood ratio", f"LR+ = {fr('sensitivity', '1 − specificity')}   ·   LR− = {fr('1 − sensitivity', 'specificity')}", ""),
        ("Relative risk", f"RR = {fr('a / (a + b)', 'c / (c + d)')}", "Exposed (a, b) vs unexposed (c, d); a, c = events."),
        ("Odds ratio", f"OR = {fr('a × d', 'b × c')}", "Used in case–control studies; ≈ RR when events are rare."),
        ("Absolute risk reduction and NNT", f"ARR = CER − EER   ·   NNT = {fr('1', 'ARR')}", "CER/EER = control/experimental event rates. RRR = ARR / CER."),
        ("Power", "Power = 1 − β", "β = type II error (false negative), usually 0.1–0.2. α = type I error (false positive), usually 0.05."),
        ("Chi-squared", f"χ<sup>2</sup> = Σ {fr('(O − E)<sup>2</sup>', 'E')}", "Categorical data; O = observed, E = expected."),
        ("Post-test odds (Bayes)", "Post-test odds = pre-test odds × LR   ·   " + f"odds = {fr('p', '1 − p')}",
         "Convert back with p = odds / (1 + odds). A positive test with LR+ 10 turns a 50% pre-test probability into ≈ 91%."),
        ("Student's t statistic", f"t = {fr('x̄<sub>1</sub> − x̄<sub>2</sub>', 'SE of the difference')}",
         "Compares two means of normally distributed data; compared with the t distribution for the degrees of freedom."),
    ]),
]

CSS = """
@page{size:A4;margin:14mm 12mm 14mm}
*{box-sizing:border-box}
body{margin:0;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;color:#111;font-size:10.5pt;line-height:1.35}
header{border-bottom:3px solid #2b3fd6;padding-bottom:8px;margin-bottom:12px}
h1{margin:0;color:#2b3fd6;font-size:24pt;letter-spacing:-.3px}
header p{margin:4px 0 0;color:#555;font-size:10pt}
section{margin-bottom:10px}
h2{font-size:13pt;margin:14px 0 6px;padding:4px 10px;color:#fff;border-radius:6px;break-after:avoid}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.eq{border:1.5px solid #ddd;border-left:5px solid var(--c);border-radius:6px;padding:6px 9px;break-inside:avoid;background:#fff}
.eq b{display:block;font-size:10pt;color:var(--c)}
.f{font-size:12.5pt;margin:5px 0 4px;text-align:center;font-family:'Times New Roman',Times,serif}
.n{font-size:8.6pt;color:#444}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 2px}
.fr>span:first-child{border-bottom:1.3px solid #111;padding:0 3px 1px}
.fr>span:last-child{padding:1px 3px 0}
.ov{border-top:1.3px solid #111;padding:0 2px}
.sep{display:block;height:6px}
.rt{font-size:190%;vertical-align:middle;line-height:1}
sub,sup{font-size:70%}
footer{margin-top:12px;font-size:8.5pt;color:#777;text-align:center}
"""


def build():
    n = sum(len(items) for _, _, items in SECTIONS)
    parts = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Key FRCA equations</title><style>{CSS}</style></head><body>",
             "<header><h1>Key FRCA equations</h1>",
             f"<p>{n} equations for the Primary FRCA: physics, physiology, pharmacology and statistics · "
             "Mindmaps for the FRCA · mindmaps-for-the-frca.onrender.com</p></header>"]
    for title, col, items in SECTIONS:
        parts.append(f'<section style="--c:{col}"><h2 style="background:{col}">{title}</h2><div class="grid">')
        for name, eq, nt in items:
            eq = eq.replace("   ·   ", '<span class="sep"></span>')
            parts.append(f'<div class="eq"><b>{name}</b><div class="f">{eq}</div>'
                         + (f'<div class="n">{nt}</div>' if nt else "") + "</div>")
        parts.append("</div></section>")
    parts.append("<footer>Check against your own sources before the exam. Corrections welcome via the site.</footer></body></html>")
    html_path = os.path.join(HERE, "frca-equations.html")
    with open(html_path, "w") as f:
        f.write("\n".join(parts))
    pdf_path = os.path.join(HERE, "frca-equations.pdf")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", "file://" + html_path], check=True, capture_output=True)
    print(f"{n} equations -> {pdf_path}")


if __name__ == "__main__":
    build()
