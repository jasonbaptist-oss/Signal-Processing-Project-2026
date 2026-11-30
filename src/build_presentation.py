import os
import zipfile
from xml.sax.saxutils import escape
from PIL import Image


EMU_PER_INCH = 914400
SLIDE_W = int(13.333 * EMU_PER_INCH)
SLIDE_H = int(7.500 * EMU_PER_INCH)


def inch(val):
    return int(round(val * EMU_PER_INCH))


def shape_rect(shape_id, name, x, y, w, h, fill_hex=None, line_hex=None, line_w=12700, radius=None):
    fill_xml = f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if fill_hex else "<a:noFill/>"
    if line_hex:
        line_xml = f'<a:ln w="{line_w}"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>'
    else:
        line_xml = "<a:ln><a:noFill/></a:ln>"

    geom = "roundRect" if radius else "rect"
    av_xml = f'<a:avLst><a:gd name="adj" fmla="val {radius}"/></a:avLst>' if radius else "<a:avLst/>"

    return f"""
    <p:sp>
      <p:nvSpPr>
        <p:cNvPr id="{shape_id}" name="{escape(name)}"/>
        <p:cNvSpPr/>
        <p:nvPr/>
      </p:nvSpPr>
      <p:spPr>
        <a:xfrm>
          <a:off x="{x}" y="{y}"/>
          <a:ext cx="{w}" cy="{h}"/>
        </a:xfrm>
        <a:prstGeom prst="{geom}">{av_xml}</a:prstGeom>
        {fill_xml}
        {line_xml}
      </p:spPr>
      <p:txBody>
        <a:bodyPr/>
        <a:lstStyle/>
        <a:p/>
      </p:txBody>
    </p:sp>"""


def shape_textbox(shape_id, name, x, y, w, h, paragraphs, fill_hex=None, line_hex=None, line_w=12700, radius=None):
    fill_xml = f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if fill_hex else "<a:noFill/>"
    line_xml = f'<a:ln w="{line_w}"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>' if line_hex else "<a:ln><a:noFill/></a:ln>"
    geom = "roundRect" if radius else "rect"
    av_xml = f'<a:avLst><a:gd name="adj" fmla="val {radius}"/></a:avLst>' if radius else "<a:avLst/>"

    p_xml_list = []
    for p in paragraphs:
        text = escape(p.get("text", ""))
        size_pt = int(p.get("size", 15) * 100)
        bold = ' b="1"' if p.get("bold", False) else ""
        italic = ' i="1"' if p.get("italic", False) else ""
        color = p.get("color", "1E293B")
        align = p.get("align", "l")
        space_after = int(p.get("space_after", 4) * 100)
        space_before = int(p.get("space_before", 0) * 100)
        bullet = p.get("bullet", False)
        font_face = p.get("font", "Cambria Math" if p.get("math", False) else "Arial")

        bu_xml = '<a:buChar char="•"/>' if bullet else "<a:buNone/>"
        mar_l = ' marL="195000" indent="-145000"' if bullet else ""

        p_xml_list.append(f"""
        <a:p>
          <a:pPr algn="{align}"{mar_l}>
            <a:spcBef><a:spcPts val="{space_before}"/></a:spcBef>
            <a:spcAft><a:spcPts val="{space_after}"/></a:spcAft>
            {bu_xml}
          </a:pPr>
          <a:r>
            <a:rPr lang="en-US" sz="{size_pt}"{bold}{italic} dirty="0">
              <a:solidFill><a:srgbClr val="{color}"/></a:solidFill>
              <a:latin typeface="{font_face}"/>
            </a:rPr>
            <a:t>{text}</a:t>
          </a:r>
        </a:p>""")

    return f"""
    <p:sp>
      <p:nvSpPr>
        <p:cNvPr id="{shape_id}" name="{escape(name)}"/>
        <p:cNvSpPr txBox="1"/>
        <p:nvPr/>
      </p:nvSpPr>
      <p:spPr>
        <a:xfrm>
          <a:off x="{x}" y="{y}"/>
          <a:ext cx="{w}" cy="{h}"/>
        </a:xfrm>
        <a:prstGeom prst="{geom}">{av_xml}</a:prstGeom>
        {fill_xml}
        {line_xml}
      </p:spPr>
      <p:txBody>
        <a:bodyPr wrap="square" lIns="105000" tIns="75000" rIns="105000" bIns="75000"/>
        <a:lstStyle/>
        {''.join(p_xml_list)}
      </p:txBody>
    </p:sp>"""


def shape_picture(shape_id, r_id, name, x, y, w, h):
    return f"""
    <p:pic>
      <p:nvPicPr>
        <p:cNvPr id="{shape_id}" name="{escape(name)}"/>
        <p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>
        <p:nvPr/>
      </p:nvPicPr>
      <p:blipFill>
        <a:blip r:embed="{r_id}"/>
        <a:stretch><a:fillRect/></a:stretch>
      </p:blipFill>
      <p:spPr>
        <a:xfrm>
          <a:off x="{x}" y="{y}"/>
          <a:ext cx="{w}" cy="{h}"/>
        </a:xfrm>
        <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
      </p:spPr>
    </p:pic>"""


def build_slide_xml(shapes_xml):
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr>
        <p:cNvPr id="1" name=""/>
        <p:cNvGrpSpPr/>
        <p:nvPr/>
      </p:nvGrpSpPr>
      <p:grpSpPr>
        <a:xfrm>
          <a:off x="0" y="0"/>
          <a:ext cx="0" cy="0"/>
          <a:chOff x="0" y="0"/>
          <a:chExt cx="0" cy="0"/>
        </a:xfrm>
      </p:grpSpPr>
      {''.join(shapes_xml)}
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def make_header_shapes(slide_num, total_slides, badge, title, subtitle):
    shapes = []
    shapes.append(shape_rect(2, "Bg", 0, 0, SLIDE_W, SLIDE_H, fill_hex="F8FAFC"))
    shapes.append(shape_rect(3, "TopBanner", 0, 0, SLIDE_W, inch(1.10), fill_hex="0F172A"))
    shapes.append(shape_rect(4, "AccentStrip", 0, inch(1.10), SLIDE_W, inch(0.05), fill_hex="2563EB"))

    shapes.append(
        shape_textbox(
            5,
            "Badge",
            inch(0.42),
            inch(0.11),
            inch(10.5),
            inch(0.28),
            [{"text": badge, "size": 10.5, "bold": True, "color": "60A5FA"}],
        )
    )
    shapes.append(
        shape_textbox(
            6,
            "Title",
            inch(0.42),
            inch(0.35),
            inch(12.4),
            inch(0.44),
            [{"text": title, "size": 20, "bold": True, "color": "FFFFFF"}],
        )
    )
    shapes.append(
        shape_textbox(
            7,
            "Subtitle",
            inch(0.42),
            inch(0.74),
            inch(12.4),
            inch(0.28),
            [{"text": subtitle, "size": 11.5, "bold": False, "color": "CBD5E1"}],
        )
    )
    shapes.append(
        shape_textbox(
            8,
            "Footer",
            inch(0.42),
            inch(7.16),
            inch(12.48),
            inch(0.24),
            [
                {
                    "text": f"IIT Kharagpur | Signal Processing for AI/ML — Aaron (24AI10015) • Srishwan (24AI10030) • Harshith (24AI10032)   |   Slide {slide_num} of {total_slides}",
                    "size": 9.5,
                    "color": "64748B",
                    "align": "r",
                }
            ],
        )
    )
    return shapes


def build_deck(output_pptx_path, fig_dir):
    slides_spec = [
        # SLIDE 1: TITLE & EXECUTIVE SUMMARY OF IMPROVEMENTS
        {
            "type": "title",
            "title": "Signal Processing for Multi-Agent LLM Debates: From Classical Fourier (CTFS/DTFS/DFT) & IIR Control to Biased Consensus Mitigation",
            "subtitle": "Team: Aaron Jason Baptist (24AI10015)  •  Katta Srishwan (24AI10030)  •  Konchada Harshith Subudhi (24AI10032)",
            "cards": [
                (
                    "1. Intuitive Questions & Classical DSP Connection",
                    [
                        "Q1 (The Problem): Why does multi-agent LLM debate cancel random errors, yet amplify any weak shared bias into 100% biased consensus?",
                        "Q2 (Spatial Analog — CTFS -> DTFS / N-Point DFT -> GFT): Across N agents, consensus m[t] is the k = 0 DC coefficient X[0], and shared bias is an in-band DC offset (ω = 0)!",
                        "Q3 (Temporal Analog — CTFT -> DTFT -> Z-Transform): Across rounds t, positive feedback is a 1st-Order IIR Filter whose pole crosses outside the unit circle (|z_p| > 1)!",
                        "Q4 (Quantizer Analog — 1-Bit ADC Dithering): LLM temperature T injects Logistic Dither Noise before a 1-bit comparator sign(·), linearizing it into tanh(v / T).",
                    ],
                ),
                (
                    "2. Highlighted Improvements from Our 4 Novel DSP Fixes",
                    [
                        "★ Fix 1 (Spatial GSP Low-Fiedler Topology): Cuts DC bias lock-in by 67.7% (from |m| = 0.99 down to 0.32) while preserving 84% non-DC spectral diversity!",
                        "★ Fix 2 (Temporal 2nd-Order IIR + High-Pass PID Damper): Suppresses Round 1–2 groupthink overshoot and boosts True Signal Recovery from 48.0% to 94.0% (+46.0% gain)!",
                        "★ Fix 3 (Dynamic Pulse-Dither + Cooling Schedule T[t]): Exploits the Stochastic Resonance SBNR peak (T* = 0.90) to jump accuracy from 25.0% (Low-T) & 54.0% (High-T) to 95.0%!",
                        "★ Fix 4 (Closed-Loop Wiener Bias Equalizer): Cuts Portfolio U.S. DC bias from 0.95 -> 0.54 (-43.2%), halves Self-Bias (0.96 -> 0.52), and raises Judge Accuracy to 92.6% (+7.4%)!",
                    ],
                ),
            ],
        },
        # SLIDE 2: Q1 - WHAT IS THE PROBLEM?
        {
            "type": "concept_math",
            "badge": "QUESTION 1 • WHAT IS THE PROBLEM IN MULTI-AGENT LLM DEBATES?",
            "title": "Why Does Multi-Agent Debate Cancel Random Errors Yet Amplify Shared Bias?",
            "subtitle": "Intuition via a Spatial Low-Pass Moving-Average Filter: High-Frequency Random Noise (ω = π) vs. Zero-Frequency DC Bias Offset (ω = 0)",
            "left_title": "1. The Debate Paradox: Random Noise vs. Coherent Bias",
            "left_bullets": [
                "How a Multi-Agent Debate Works: In Round t = 1, N LLM agents answer independently. In Rounds t = 2..R, each agent reads its neighbors' answers in the prompt and updates its binary decision σ_i(t) ∈ {-1, +1}.",
                "Why Debate Helps Factual Reasoning: Uncorrelated random hallucinations flip signs across agents (+1, -1, +1, -1) and cancel out when averaged.",
                "Why Debate Fails on Bias (The Problem): When agents share even a weak training bias (e.g., 52% vs. 48% preference), reading peers' prompts triggers a positive feedback cascade that locks 100% of agents into unanimous biased consensus (|m| → 1.0) within 2 rounds!",
            ],
            "left_eq_title": "LaTeX Signal Decomposition at Round t = 1:",
            "left_eq_lines": [
                "$$v_i[1] = s_i \\;\\text{(True Signal)} + b_0 \\;\\text{(Shared DC Bias)} + \\nu_i \\;\\text{(Random Error)}$$",
                "$$\\mathbf{y}_{\\text{social}}[t] = \\mathbf{A}\\,\\mathbf{x}[t], \\qquad y_i[t] = \\sum_{j \\neq i} A_{ij}\\,\\sigma_j[t]$$",
            ],
            "right_title": "2. Signal Processing Proof: Low-Pass Filter Passband!",
            "right_bullets": [
                "High-Frequency Random Error Signal (ω = π): Across N = 4 agents, uncorrelated errors alternate signs node-to-node. Passing ν through the spatial low-pass filter A cancels them to zero!",
                "Zero-Frequency Shared Bias Signal (DC, ω = 0): Because all LLMs share the same training bias direction +b_0, the bias vector is completely flat across all nodes—sitting at 0 Hz (DC) right inside the passband of A!",
            ],
            "right_eq_title": "LaTeX Passband Amplification vs. Stopband Cancellation:",
            "right_eq_lines": [
                "$$\\boldsymbol{\\nu}_{\\text{high-freq}} = \\begin{bmatrix} +1 & -1 & +1 & -1 \\end{bmatrix}^T \\;\\xrightarrow{\\text{Filter } \\mathbf{A}}\\; \\mathbf{A}\\boldsymbol{\\nu} = \\mathbf{0} \\;\\;(\\text{Canceled!})$$",
                "$$\\mathbf{b}_{\\text{DC-bias}} = \\begin{bmatrix} +b_0 & +b_0 & +b_0 & +b_0 \\end{bmatrix}^T \\;\\xrightarrow{\\text{Filter } \\mathbf{A}}\\; \\mathbf{A}\\mathbf{b} = d\\,\\mathbf{b} \\;\\;(\\text{Amplified by } d\\text{!})$$",
            ],
            "highlight_banner": "KEY INSIGHT: Prompt aggregation y[t] = A x[t] is a Spatial Low-Pass Filter. It cancels high-frequency random errors (ω = π), but passes and regeneratively amplifies coherent DC bias (ω = 0)!",
        },
        # SLIDE 3: Q2 - CLASSICAL FOURIER ANALOG (CTFS, DTFS, CTFT, DTFT, DFT)
        {
            "type": "concept_math",
            "badge": "QUESTION 2 • WHAT IS THE ANALOG IN CLASSICAL SIGNAL PROCESSING (CTFS, DTFS, CTFT, DTFT, DFT)?",
            "title": "Connecting Classical Fourier Transforms (CTFS / DTFS / CTFT / DTFT / DFT) to Debates",
            "subtitle": "A multi-agent debate has TWO signal dimensions: Space across N agents (DTFS / DFT → GFT) and Time across R rounds (DTFT → Z-Transform)",
            "left_title": "1. Across N Agents (Spatial Domain): DTFS & N-Point DFT → GFT",
            "left_bullets": [
                "CTFS / CTFT (Continuous Signals): Decomposes x(t) into continuous harmonics e^{jωt}, where ω = 0 is the continuous DC integral.",
                "DTFS / N-Point DFT (N Agents on a Periodic Ring Graph!): For N discrete points x[0..N-1] on a circle, the k = 0 DC term X[0] is N times the average! The DFT sinusoids e^{j(2π/N)kn} are literally the eigenvectors of the Ring Graph shift matrix!",
                "Graph Fourier Transform (GFT — Generalizing DFT to Any Network): Replacing the Ring Graph with any debate graph G=(V,E), the eigenvectors U = [u_0..u_{N-1}] of the Graph Laplacian L = D - A define the exact generalized DFT!",
            ],
            "left_eq_title": "LaTeX Spatial Transform Equations (N-Point DFT → GFT):",
            "left_eq_lines": [
                "$$X_{\\text{DFT}}[k] = \\frac{1}{\\sqrt{N}} \\sum_{n=0}^{N-1} x[n]\\, e^{-j\\frac{2\\pi}{N}kn} \\quad\\Longrightarrow\\quad X_{\\text{DFT}}[0] = \\sqrt{N}\\,m$$",
                "$$\\hat{\\mathbf{x}}_{\\text{GFT}}[t] = \\mathbf{U}^T \\mathbf{x}[t], \\qquad \\hat{x}_k[t] = \\mathbf{u}_k^T \\mathbf{x}[t] = \\sum_{i=1}^{N} u_{k,i}\\,\\sigma_i[t]$$",
            ],
            "right_title": "2. Across R Debate Rounds (Time Domain): DTFT → Z-Transform",
            "right_bullets": [
                "DTFT (Discrete-Time Fourier Transform across rounds t): Measures round-to-round temporal frequency ω_t (where ω_t = 0 is steady-state consensus lock-in and ω_t = π is round-to-round oscillation).",
                "Why Extend DTFT to the Z-Transform? When positive feedback loop gain G_k > 1, consensus explodes exponentially as (G_k)^t. The DTFT sum does not converge for G_k > 1, whereas the Z-Transform pinpoints the exact instability as a Pole outside the Unit Circle (|z_p| > 1)!",
            ],
            "right_eq_title": "LaTeX Temporal Transform Equations (DTFT → Z-Transform):",
            "right_eq_lines": [
                "$$\\hat{X}_k\\big(e^{j\\omega_t}\\big) = \\sum_{t=-\\infty}^{\\infty} \\hat{x}_k[t]\\, e^{-j\\omega_t t} = \\sum_{t=0}^{\\infty} \\hat{x}_k[t]\\, e^{-j\\omega_t t} \\;\\;(\\text{Causal: } \\hat{x}_k[t]=0 \\text{ for } t<0)$$",
                "$$\\hat{X}_k(z) = \\sum_{t=-\\infty}^{\\infty} \\hat{x}_k[t]\\, z^{-t} = \\sum_{t=0}^{\\infty} \\hat{x}_k[t]\\, z^{-t} \\;\\;(\\text{Pole Stability } z = r e^{j\\omega_t})$$",
            ],
            "highlight_banner": "CLASSICAL DSP BRIDGE: N-Point DFT across agents generalizes to the Graph Fourier Transform (GFT), while DTFT across debate rounds generalizes to the Z-Transform!",
        },
        # SLIDE 4: Q3 - STEP-BY-STEP SPATIAL GFT PROOF
        {
            "type": "concept_math",
            "badge": "QUESTION 3 • HOW DOES THE SPATIAL GFT WORK STEP-BY-STEP? (THE DFT ANALOG)",
            "title": "Spatial Proof: Why Group Consensus m[t] Is the k = 0 DC Coefficient of the GFT",
            "subtitle": "How the Graph Laplacian L = D - A measures spatial disagreement frequency μ_k and separates DC consensus from AC diversity",
            "left_title": "1. Graph Laplacian L = D - A as Spatial Frequency Operator",
            "left_bullets": [
                "In 1D DSP, the 2nd-difference operator (-x[n-1] + 2x[n] - x[n+1]) measures signal curvature/frequency. On a graph, L = D - A is that exact operator!",
                "Dirichlet Disagreement Energy: Multiplying x^T L x sums the squared opinion differences (σ_i - σ_j)^2 across all connected agent pairs.",
                "Eigenvalue Spectrum (Graph Frequencies): L u_k = μ_k u_k yields orthonormal modes U = [u_0..u_{N-1}] with frequencies 0 = μ_0 ≤ μ_1 ≤ ... ≤ μ_{N-1}.",
            ],
            "left_eq_title": "LaTeX Graph Laplacian & Spatial Disagreement Frequency:",
            "left_eq_lines": [
                "$$\\mathbf{L} = \\mathbf{D} - \\mathbf{A}, \\qquad \\mathbf{x}^T \\mathbf{L} \\mathbf{x} = \\frac{1}{2} \\sum_{i=1}^{N} \\sum_{j=1}^{N} A_{ij}\\big(\\sigma_i - \\sigma_j\\big)^2$$",
                "$$\\mathbf{L}\\,\\mathbf{u}_k = \\mu_k\\,\\mathbf{u}_k, \\qquad 0 = \\mu_0 \\le \\mu_1 \\;(\\text{Fiedler}) \\le \\dots \\le \\mu_{N-1}$$",
            ],
            "right_title": "2. Exact Proof: Consensus m[t] === Normalized DC Mode hat_x_0[t]",
            "right_bullets": [
                "Zero Frequency (k = 0, μ_0 = 0): Since every row of L = D - A sums to zero (L·1 = 0), the 0-th eigenvector is ALWAYS the flat DC vector u_0 = (1/√N)[1, 1, ..., 1]^T.",
                "Projecting x[t] onto u_0 proves that the paper's consensus m[t] is 1/√N times the k = 0 DC GFT coefficient hat_x_0[t]!",
                "Higher Modes (k = 1..N-1): Represent AC spatial disagreement & multi-cluster diversity. Biased lock-in (|m|=1) means 100% energy collapse into DC (k=0)!",
            ],
            "right_eq_title": "LaTeX Proof that Consensus m[t] Is the k = 0 DC Mode:",
            "right_eq_lines": [
                "$$\\mathbf{u}_0 = \\frac{1}{\\sqrt{N}} \\begin{bmatrix} 1 & 1 & \\dots & 1 \\end{bmatrix}^T \\quad (\\mu_0 = 0, \\;\\text{Zero Disagreement})$$",
                "$$\\hat{x}_0[t] = \\mathbf{u}_0^T \\mathbf{x}[t] = \\frac{1}{\\sqrt{N}} \\sum_{i=1}^{N} \\sigma_i[t] = \\sqrt{N}\\,m[t] \\;\\Longrightarrow\\; \\boxed{m[t] = \\frac{1}{\\sqrt{N}}\\,\\hat{x}_0[t]}$$",
            ],
            "highlight_banner": "SPATIAL PROOF SUMMARY: Consensus m[t] is the k = 0 DC GFT coefficient (μ_0 = 0). Preventing biased lock-in requires keeping signal energy alive in the AC diversity modes hat_x_k[t] (k ≥ 1)!",
        },
        # SLIDE 5: Q4 - TEMPORAL IIR & Z-TRANSFORM PROOF
        {
            "type": "concept_math",
            "badge": "QUESTION 4 • WHY DOES BIASED CONSENSUS EXPLODE? (TEMPORAL IIR & Z-TRANSFORM PROOF)",
            "title": "Diagonalizing A into N Decoupled 1st-Order Temporal IIR Filters H_k(z)",
            "subtitle": "Just as the DFT diagonalizes a circulant filter, U^T A U = diag(α_0..α_{N-1}) decouples the debate into N scalar IIR feedback loops",
            "left_title": "1. Proof that U^T A U Is a Purely Diagonal Matrix",
            "left_bullets": [
                "For a graph of degree d = z_bar, A = dI - L. Multiplying A by eigenvector u_k gives A u_k = (dI - L)u_k = (d - μ_k)u_k = α_k u_k.",
                "Because the GFT basis vectors are orthonormal (u_i^T u_j = 1 if i=j else 0), Entry (i,j) of U^T A U is α_j(u_i^T u_j), which is 0 everywhere off the diagonal!",
                "Pre-multiplying the linearized state update by U^T decouples the coupled N-agent matrix recursion into N parallel scalar equations!",
            ],
            "left_eq_title": "LaTeX Matrix Diagonalization Proof (U^T A U):",
            "left_eq_lines": [
                "$$\\mathbf{A}\\,\\mathbf{u}_k = (d\\mathbf{I} - \\mathbf{L})\\mathbf{u}_k = (d - \\mu_k)\\mathbf{u}_k = \\alpha_k\\,\\mathbf{u}_k$$",
                "$$\\mathbf{U}^T \\mathbf{A} \\mathbf{U} = \\operatorname{diag}(\\alpha_0, \\alpha_1, \\dots, \\alpha_{N-1}), \\qquad \\alpha_k = d - \\mu_k$$",
            ],
            "right_title": "2. Mode-k Temporal IIR Filter & Unit-Circle Stability Pole",
            "right_bullets": [
                "Each spatial mode k evolves as a 1st-Order IIR Filter with loop gain G_k = λ(d - μ_k)/T.",
                "Taking the Z-Transform (hat_x_k[t+1] ↔ z hat_X_k(z)) gives the Transfer Function H_k(z) with pole at z_{p,k} = G_k.",
                "For the DC Consensus Mode (k = 0, μ_0 = 0, d = ρN): The pole is z_{p,0} = (λρN)/T. When z_{p,0} > 1, the pole crosses OUTSIDE the unit circle (|z| > 1), causing exponential (z_{p,0})^t latch-up!",
            ],
            "right_eq_title": "LaTeX Mode-k IIR Difference Equation & Z-Transform:",
            "right_eq_lines": [
                "$$\\hat{x}_k[t+1] = G_k\\,\\hat{x}_k[t] + \\frac{1}{T}\\,\\hat{u}_k[t], \\qquad G_k = \\frac{\\lambda(d - \\mu_k)}{T}$$",
                "$$\\boxed{H_k(z) = \\frac{\\hat{X}_k(z)}{\\hat{U}_k(z)} = \\frac{\\frac{1}{T}\\,z^{-1}}{1 - G_k\\,z^{-1}}, \\qquad z_{p,0} = G_0 = \\frac{\\lambda\\,\\rho\\,N}{T} > 1 \\;(\\text{Unstable!})}$$",
            ],
            "highlight_banner": "TEMPORAL IIR PROOF: The 'phase transition' at (λρN)/T = 1 is literally the Nyquist / Unit-Circle IIR Pole Crossing z_{p,0} = 1, where the feedback loop transitions from BIBO stable to regenerative latch-up!",
        },
        # SLIDE 6: SIMULATION PROOF 1 (BASELINE & POLES)
        {
            "type": "result_slide",
            "badge": "SIMULATION PROOF 1 • BASELINE INSTABILITY & CLOSED-LOOP POLE LOCUS",
            "title": "Baseline Diagnosis: When IIR Pole z_{p,0} > 1, Any Tiny DC Bias Latches to |m| = 1.0",
            "subtitle": "Validating the Fokker-Planck Drift-Diffusion PDE (a), Microscopic 1-Bit Loop (b), and Unit-Circle Pole Crossing z_{p,0}(T) (c)",
            "image": os.path.join(fig_dir, "fig1_baseline_phase_and_poles.png"),
            "metric_cards": [
                ("Dense Graph (ρ = 1.0) Pole", "z_p = 4.25 at T = 0.2", "Crosses |z_p| = 1 at T_c = 0.85 (Unstable)", "FEE2E2", "991B1B"),
                ("Low-Dither Bias Lock-In", "|m(R)| = 1.000", "100% biased saturation even at tiny b = 0.1", "FEF3C7", "92400E"),
                ("Sparse Graph (ρ = 0.4) Pole", "T_c: 0.85 → 0.34", "59.9% wider BIBO stable operating window", "DCFCE7", "166534"),
            ],
            "bottom_eq": "$$H_0(z) = \\frac{\\frac{1}{T}z^{-1}}{1 - z_{p,0}\\,z^{-1}}, \\qquad z_{p,0} = \\frac{\\lambda\\,\\rho\\,N}{T} > 1 \\;\\Longrightarrow\\; m[t] \\propto (z_{p,0})^t \\to \\pm 1.0 \\;\\text{(Regenerative Latch-Up)}$$",
            "bottom_note": "Diagnosis: In the un-intervened baseline (Panels a–b), low dither T < 0.85 pushes the closed-loop pole z_{p,0} outside the unit circle (Panel c), amplifying weak DC bias into total lock-in.",
        },
        # SLIDE 7: Q5 - 1-BIT ADC DITHERING & NL-ARX SYSTEM ID
        {
            "type": "concept_math",
            "badge": "QUESTION 5 • WHY DOES TEMPERATURE T STOP BIAS LOCK-IN? (1-BIT ADC DITHERING PROOF)",
            "title": "Proof: LLM Temperature T Is Logistic Dither Noise in a 1-Bit ADC Quantizer",
            "subtitle": "How adding thermal dither noise linearizes the 1-bit comparator sign(v_i) into tanh(v_i / T) and enables NL-ARX System ID",
            "left_title": "1. Proof: Softmax at Temp T === Dithered 1-Bit ADC",
            "left_bullets": [
                "Each LLM Agent Is a 1-Bit ADC: Internally, Agent i computes a continuous logit score v_i ∈ (-∞, +∞), but in the prompt it can only transmit a 1-bit choice σ_i ∈ {-1, +1}.",
                "At T → 0 (Un-Dithered Comparator): σ_i = sign(v_i) has INFINITE slope at 0, clamping 100% of agents onto a tiny +0.05 bias in Round 1!",
                "Dithering Equivalence: Softmax sampling at temperature T is 100% identical to adding Logistic Dither Noise ε_i ~ Logistic(0, T/2) before sign(·), smoothing the cliff into tanh(v_i / T) with finite slope 1/T!",
            ],
            "left_eq_title": "LaTeX Proof of 1-Bit Dithering & Quantizer Linearization:",
            "left_eq_lines": [
                "$$P(\\sigma_i = +1) = \\frac{1}{1 + e^{-2v_i/T}} \\;\\equiv\\; P\\big(\\underbrace{\\operatorname{sign}(v_i + \\varepsilon_i)}_{\\varepsilon_i \\,\\sim\\, \\operatorname{Logistic}(0,\\,T/2)} = +1\\big)$$",
                "$$\\boxed{\\mathbb{E}[\\sigma_i] = (+1)P(+1) + (-1)P(-1) = \\tanh\\!\\left(\\frac{v_i}{T}\\right), \\qquad \\left.\\frac{d}{dv_i}\\tanh\\!\\left(\\frac{v_i}{T}\\right)\\right|_{0} = \\frac{1}{T}}$$",
            ],
            "right_title": "2. NL-ARX System Identification of Gain & DC Bias",
            "right_bullets": [
                "Black-Box Channel Identification: Before we can cancel an LLM's bias, we must measure its hidden conformity gain λ_i and intrinsic DC offset h_i^bias from trajectory data m[t] → m[t+1].",
                "NL-ARX Model Structure: m[t] is the AutoRegressive (AR) state and b[t] is the eXogenous (X) perturbation wrapped in the Nonlinear (NL) tanh quantizer curve.",
                "Minimizing Huber loss cleanly separates feedback gain hat_λ_i from DC bias hat_h_i^bias across all 11 LLM families!",
            ],
            "right_eq_title": "LaTeX NL-ARX System Identification Estimator:",
            "right_eq_lines": [
                "$$\\hat{m}[t+1] = \\tanh\\!\\Big(\\frac{1}{T}\\big(\\lambda_i\\,\\bar{z}\\,m[t] + b[t] + h_i^{\\text{bias}}\\big)\\Big)$$",
                "$$\\big(\\hat{\\lambda}_i,\\, \\hat{h}_i^{\\text{bias}}\\big) = \\arg\\min_{\\lambda,\\, h^{\\text{bias}}} \\sum_{t=1}^{R-1} \\mathcal{L}_{\\text{Huber}}\\!\\Big(m[t+1] - \\hat{m}[t+1]\\Big)$$",
            ],
            "highlight_banner": "QUANTIZATION PROOF: Turning up temperature T injects Logistic Dither Noise that reduces quantizer gain from ∞ to 1/T, pulling the closed-loop IIR pole z_{p,0} = (λρN)/T back inside the unit circle!",
        },
        # SLIDE 8: SIMULATION PROOF 2 (DITHERING & NL-ARX)
        {
            "type": "result_slide",
            "badge": "SIMULATION PROOF 2 • DITHERED QUANTIZER LINEARIZATION & NL-ARX RECOVERY",
            "title": "Validating 1-Bit Quantizer Linearization tanh(x/T) & NL-ARX System Identification",
            "subtitle": "Dithering prevents Round-1 quantization clamping (a), while NL-ARX recovers exact feedback gain & DC offset across 5 LLMs (b)",
            "image": os.path.join(fig_dir, "fig2_dithering_and_nlarx.png"),
            "metric_cards": [
                ("Un-Dithered Output (T = 0.05)", "tanh(0.12/0.05) = +0.98", "Tiny +0.12 bias clips to 98% saturation!", "FEE2E2", "991B1B"),
                ("Dithered Output (T = 0.90)", "tanh(0.12/0.90) = +0.13", "86.7% reduction in Round-1 bias clamping!", "DCFCE7", "166534"),
                ("NL-ARX System ID Error", "Huber Loss = 0.0199", "Recovers λ_hat & h_hat within < 0.02 MAE", "DBEAFE", "1E40AF"),
            ],
            "bottom_eq": "$$\\text{At } x_0 = +0.12: \\quad \\mathbb{E}[\\sigma]\\big|_{T=0.05} = +0.982 \\;(\\text{Clamped}) \\quad\\xrightarrow{\\text{Dither } T=0.90}\\quad \\mathbb{E}[\\sigma]\\big|_{T=0.90} = +0.132 \\;(\\text{Linearized!})$$",
            "bottom_note": "Identified Profiles (Panel b): GPT-4.1 exhibits negative conformity (λ_hat = -0.45), DeepSeek-V3 exhibits strong positive conformity (λ_hat = +0.59, h_hat = -0.17), and GPT-4.1-Nano has high DC bias (h_hat = +0.32).",
        },
        # SLIDE 9: NOVEL CONTRIBUTION 1 (SPATIAL GSP FIX)
        {
            "type": "result_slide",
            "badge": "NOVEL CONTRIBUTION 1 (SPATIAL GSP FIX) • LOW-FIEDLER SPECTRAL TOPOLOGY DESIGN",
            "title": "Fix 1 (Spatial Domain): Shaping Laplacian Eigenvalue μ_1 Cuts DC Bias by 67.7%",
            "subtitle": "What Was Broken: Dense/random graphs kill AC modes X[k] (k≥1) | How We Fixed It: Low-Fiedler Modular, Ring & Small-World Topologies",
            "image": os.path.join(fig_dir, "fig3_gsp_spectral_topologies.png"),
            "metric_cards": [
                ("Baseline All-to-All / ER", "DC Bias |m| = 0.99 / 0.84", "Only 1.3%–29% non-DC diversity energy survives", "FEE2E2", "991B1B"),
                ("Ours: Modular SBM / Ring", "DC Bias |m| = 0.35 / 0.32", "67.7% reduction in global DC bias lock-in!", "DCFCE7", "166534"),
                ("Non-DC Spectral Diversity", "1.3% → 83.9% Energy", "Traps 68%–84% energy in AC modes hat_x_k (k≥1)", "DBEAFE", "1E40AF"),
            ],
            "bottom_eq": "$$z_{p,1} = \\frac{\\lambda(d - \\mu_1)}{T}, \\qquad \\text{Spectral Diversity Ratio } \\mathcal{D}_{\\text{GFT}}[t] = \\frac{\\sum_{k=1}^{N-1} |\\hat{x}_k[t]|^2}{\\sum_{k=0}^{N-1} |\\hat{x}_k[t]|^2} \\;\\xrightarrow{\\text{Low } \\mu_1 \\in [0.74, 1.35]}\\; 83.9\\%$$",
            "bottom_note": "Improvement Highlight: At identical mean degree d = 4, lowering Fiedler frequency μ_1 from 16.0 (Complete) to 0.74 (Ring) and 1.35 (Modular SBM) keeps AC mode hat_x_1[t] active and slashes DC bias from 0.99 to 0.32!",
        },
        # SLIDE 10: NOVEL CONTRIBUTION 2 (TEMPORAL PID/IIR CONTROL FIX)
        {
            "type": "result_slide",
            "badge": "NOVEL CONTRIBUTION 2 (TEMPORAL DSP FIX) • 2ND-ORDER IIR + HIGH-PASS PID DAMPER",
            "title": "Fix 2 (Time Domain): High-Pass Derivative Damping Boosts Signal Recovery to 94%",
            "subtitle": "What Was Broken: 1st-order memoryless loop latches onto Round 1–2 slew spikes | How We Fixed It: IIR Memory + High-Pass Damper (1 - z^-1)",
            "image": os.path.join(fig_dir, "fig4_temporal_iir_pid_control.png"),
            "metric_cards": [
                ("Baseline Memoryless Loop", "48.0% Signal Accuracy", "Latches permanently onto opposing Round-1 bias", "FEE2E2", "991B1B"),
                ("Ours: High-Pass PID + IIR", "94.0% Signal Accuracy", "+46.0% accuracy gain by braking early overshoot!", "DCFCE7", "166534"),
                ("Early-Round Bias Suppression", "0.63 → 0.22 at Round 2", "65.1% reduction in Round-2 groupthink surge", "DBEAFE", "1E40AF"),
            ],
            "bottom_eq": "$$s_i[t] = (1-\\alpha)(\\mathbf{A}\\mathbf{x}[t-1])_i + \\alpha\\,s_i[t-1], \\qquad v_i[t] = \\lambda_i\\,s_i[t] + u_i[t] - \\underbrace{K_d\\big(m[t-1] - m[t-2]\\big)}_{\\text{High-Pass Damper } H_{\\text{HP}}(e^{j\\omega_t}) = K_d(1 - e^{-j\\omega_t})}$$",
            "bottom_note": "Improvement Highlight: The backward-difference filter (1 - z^-1) has zero gain at steady-state DC (ω_t = 0) and maximum gain at high temporal frequencies—braking Round 1–2 bias spikes so the true task signal wins (94.0% vs 48.0%)!",
        },
        # SLIDE 11: NOVEL CONTRIBUTION 3 (DYNAMIC DITHERING & STOCHASTIC RESONANCE)
        {
            "type": "result_slide",
            "badge": "NOVEL CONTRIBUTION 3 (QUANTIZER FIX) • STOCHASTIC RESONANCE & DYNAMIC T[t]",
            "title": "Fix 3 (Quantizer Domain): Pulse-Dither + Cooling Schedule Reaches 95% Accuracy",
            "subtitle": "What Was Broken: Static T either latches bias (Low T) or blurs readout (High T) | How We Fixed It: Time-Varying Schedule T[t]",
            "image": os.path.join(fig_dir, "fig5_dithering_schedules_sbnr.png"),
            "metric_cards": [
                ("Static Low Dither (T = 0.22)", "25.0% Final Accuracy", "Under-dithered quantizer latches onto wrong bias", "FEE2E2", "991B1B"),
                ("Static High Dither (T = 1.35)", "54.0% Final Accuracy", "Excessive thermal dither noise blurs final readout", "FEF3C7", "92400E"),
                ("Ours: Pulse-Dither + Cooling", "95.0% Final Accuracy", "+70% over Low-T & +41% over High-T (SBNR = 1.60)", "DCFCE7", "166534"),
            ],
            "bottom_eq": "$$\\operatorname{SBNR}(T) = \\frac{\\mathbb{E}[m_{\\text{signal}}]^2}{\\mathbb{E}[m_{\\text{bias}}]^2 + \\sigma_{\\text{thermal}}^2(T)} \\;\\;(\\text{Peaks at } T^* = 0.90), \\qquad T[t] = T_{\\text{pulse}}\\,\\mathbb{I}(t \\le 2) + T_{\\max}\\,\\gamma^{t-2}\\,\\mathbb{I}(t > 2)$$",
            "bottom_note": "Improvement Highlight: Injecting a high-temperature dither burst (T = 1.40) in Rounds 1–2 unlocks early quantization bias clamping, and cooling to T = 0.30 in Rounds 5–7 filters out thermal noise to achieve 95.0% accuracy!",
        },
        # SLIDE 12: NOVEL CONTRIBUTION 4 (WIENER EQUALIZER & MASTER SUMMARY)
        {
            "type": "result_slide",
            "badge": "NOVEL CONTRIBUTION 4 (ESTIMATION FIX) • CLOSED-LOOP WIENER EQUALIZER & OVERALL SUMMARY",
            "title": "Fix 4 (Estimation Domain): Wiener Equalizer Cuts Bias by 75% & Hits 92.6% Accuracy",
            "subtitle": "Closing the NL-ARX Loop with Pre-Emphasis DC Bias Subtraction and Minimum-Variance Inverse-MSE Agent Weighting",
            "image": os.path.join(fig_dir, "fig6_wiener_realworld_benchmarks.png"),
            "metric_cards": [
                ("Pure DC Bias Trajectory |m|", "1.00 → 0.49 → 0.25", "75.0% bias reduction vs Homo & 49.0% vs Mix!", "DCFCE7", "166534"),
                ("Portfolio U.S. DC Bias", "0.95 → 0.86 → 0.54", "43.2% bias reduction + highest excess return!", "DBEAFE", "1E40AF"),
                ("Evaluator Self-Bias & Acc", "Bias 0.96→0.52 | Acc 92.6%", "+7.4% accuracy gain while halving self-bias!", "F3E8FF", "6B21A8"),
            ],
            "bottom_eq": "$$v_i'[t] = v_i[t] - \\hat{h}_i^{\\text{bias}} \\;\\text{(Pre-Emphasis DC Cancellation)}, \\qquad \\hat{m}_{\\text{Wiener}}[t] = \\sum_{i=1}^{N} w_i^*\\,\\sigma_i[t], \\quad w_i^* = \\frac{\\big(\\sigma_i^2 + (\\hat{h}_i^{\\text{bias}})^2\\big)^{-1}}{\\sum_{j=1}^{N}\\big(\\sigma_j^2 + (\\hat{h}_j^{\\text{bias}})^2\\big)^{-1}}$$",
            "bottom_note": "Complete Pipeline Summary: Combining Spatial GSP (Fix 1) + Temporal IIR/PID Control (Fix 2) + Dynamic Pulse Dithering (Fix 3) + Closed-Loop Wiener Equalization (Fix 4) delivers state-of-the-art debiasing and accuracy across all tasks!",
        },
    ]

    total_slides = len(slides_spec)
    slide_xml_files = {}
    slide_rels_files = {}
    media_files = {}
    img_counter = 1

    for idx, spec in enumerate(slides_spec, start=1):
        shapes = []
        rels = []
        stype = spec.get("type", "concept_math")

        if stype == "title":
            shapes.append(shape_rect(2, "TitleBg", 0, 0, SLIDE_W, SLIDE_H, fill_hex="0F172A"))
            shapes.append(shape_rect(3, "TopAccent", 0, 0, SLIDE_W, inch(0.12), fill_hex="3B82F6"))
            shapes.append(
                shape_textbox(
                    4,
                    "Tagline",
                    inch(0.60),
                    inch(0.38),
                    inch(12.1),
                    inch(0.34),
                    [{"text": "IIT KHARAGPUR • SIGNAL PROCESSING FOR AI/ML (SEMESTER 5) • MINI-PROJECT PRESENTATION", "size": 12, "bold": True, "color": "60A5FA"}],
                )
            )
            shapes.append(
                shape_textbox(
                    5,
                    "MainTitle",
                    inch(0.60),
                    inch(0.76),
                    inch(12.1),
                    inch(1.36),
                    [{"text": spec["title"], "size": 24.5, "bold": True, "color": "FFFFFF"}],
                )
            )
            shapes.append(
                shape_textbox(
                    6,
                    "SubTitle",
                    inch(0.60),
                    inch(2.16),
                    inch(12.1),
                    inch(0.46),
                    [{"text": spec["subtitle"], "size": 13, "bold": False, "color": "93C5FD"}],
                )
            )

            for c_idx, (c_title, c_bullets) in enumerate(spec["cards"]):
                cx = inch(0.60 + c_idx * 6.15)
                cy = inch(2.74)
                cw = inch(5.98)
                ch = inch(4.42)
                border_col = "3B82F6" if c_idx == 0 else "10B981"
                title_col = "60A5FA" if c_idx == 0 else "34D399"
                p_list = [{"text": c_title, "size": 15, "bold": True, "color": title_col, "space_after": 8}]
                for b in c_bullets:
                    p_list.append({"text": b, "size": 11.8, "color": "F1F5F9", "bullet": True, "space_after": 6})
                shapes.append(
                    shape_textbox(
                        10 + c_idx,
                        f"Card{c_idx}",
                        cx,
                        cy,
                        cw,
                        ch,
                        p_list,
                        fill_hex="1E293B",
                        line_hex=border_col,
                        line_w=19050,
                        radius=15000,
                    )
                )

        elif stype == "concept_math":
            shapes.extend(make_header_shapes(idx, total_slides, spec["badge"], spec["title"], spec["subtitle"]))

            # Left Concept Card (top portion)
            lp = [{"text": spec["left_title"], "size": 14.5, "bold": True, "color": "1E3A8A", "space_after": 6}]
            for b in spec["left_bullets"]:
                lp.append({"text": b, "size": 11.8, "color": "1E293B", "bullet": True, "space_after": 5})
            shapes.append(
                shape_textbox(
                    30,
                    "LeftConcept",
                    inch(0.42),
                    inch(1.26),
                    inch(6.12),
                    inch(3.45),
                    lp,
                    fill_hex="FFFFFF",
                    line_hex="CBD5E1",
                    radius=12000,
                )
            )

            # Left LaTeX Math Block (dedicated multi-line display equation box)
            leq = [{"text": spec["left_eq_title"], "size": 11.5, "bold": True, "color": "1D4ED8", "space_after": 4}]
            for eq_line in spec["left_eq_lines"]:
                leq.append({
                    "text": eq_line,
                    "size": 11.5,
                    "bold": True,
                    "color": "0F172A",
                    "align": "c",
                    "math": True,
                    "space_before": 3,
                    "space_after": 4,
                })
            shapes.append(
                shape_textbox(
                    31,
                    "LeftMathBox",
                    inch(0.42),
                    inch(4.80),
                    inch(6.12),
                    inch(1.62),
                    leq,
                    fill_hex="EFF6FF",
                    line_hex="60A5FA",
                    line_w=19050,
                    radius=12000,
                )
            )

            # Right Concept Card (top portion)
            rp = [{"text": spec["right_title"], "size": 14.5, "bold": True, "color": "065F46", "space_after": 6}]
            for b in spec["right_bullets"]:
                rp.append({"text": b, "size": 11.8, "color": "1E293B", "bullet": True, "space_after": 5})
            shapes.append(
                shape_textbox(
                    32,
                    "RightConcept",
                    inch(6.78),
                    inch(1.26),
                    inch(6.12),
                    inch(3.45),
                    rp,
                    fill_hex="FFFFFF",
                    line_hex="CBD5E1",
                    radius=12000,
                )
            )

            # Right LaTeX Math Block (dedicated multi-line display equation box)
            req = [{"text": spec["right_eq_title"], "size": 11.5, "bold": True, "color": "047857", "space_after": 4}]
            for eq_line in spec["right_eq_lines"]:
                req.append({
                    "text": eq_line,
                    "size": 11.5,
                    "bold": True,
                    "color": "0F172A",
                    "align": "c",
                    "math": True,
                    "space_before": 3,
                    "space_after": 4,
                })
            shapes.append(
                shape_textbox(
                    33,
                    "RightMathBox",
                    inch(6.78),
                    inch(4.80),
                    inch(6.12),
                    inch(1.62),
                    req,
                    fill_hex="ECFDF5",
                    line_hex="34D399",
                    line_w=19050,
                    radius=12000,
                )
            )

            # Bottom Highlight Banner
            shapes.append(
                shape_textbox(
                    34,
                    "HighlightBanner",
                    inch(0.42),
                    inch(6.50),
                    inch(12.48),
                    inch(0.56),
                    [{"text": spec["highlight_banner"], "size": 12, "bold": True, "color": "1E293B", "align": "c"}],
                    fill_hex="FEF3C7",
                    line_hex="F59E0B",
                    line_w=19050,
                    radius=10000,
                )
            )

        elif stype == "result_slide":
            shapes.extend(make_header_shapes(idx, total_slides, spec["badge"], spec["title"], spec["subtitle"]))

            # Top 3 Highlighted Quantitative Improvement Cards (Baseline -> Ours -> % Improvement)
            cards = spec.get("metric_cards", [])
            for m_idx, (m_title, m_big, m_sub, bg_hex, fg_hex) in enumerate(cards):
                cx = inch(0.42 + m_idx * 4.22)
                cy = inch(1.22)
                cw = inch(4.04)
                ch = inch(0.96)
                mp = [
                    {"text": m_title.upper(), "size": 9.5, "bold": True, "color": fg_hex, "align": "c", "space_after": 2},
                    {"text": m_big, "size": 16, "bold": True, "color": fg_hex, "align": "c", "space_after": 2},
                    {"text": m_sub, "size": 10, "bold": False, "color": "1E293B", "align": "c", "space_after": 0},
                ]
                shapes.append(
                    shape_textbox(
                        40 + m_idx,
                        f"MetricCard{m_idx}",
                        cx,
                        cy,
                        cw,
                        ch,
                        mp,
                        fill_hex=bg_hex,
                        line_hex=fg_hex,
                        line_w=19050,
                        radius=14000,
                    )
                )

            # Center Embedded Figure
            if "image" in spec and os.path.exists(spec["image"]):
                img_path = spec["image"]
                img_name = f"image{img_counter}.png"
                r_id = f"rIdImg{img_counter}"
                img_counter += 1
                media_files[f"ppt/media/{img_name}"] = img_path
                rels.append((r_id, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", f"../media/{img_name}"))

                with Image.open(img_path) as im:
                    iw, ih = im.size
                box_w = inch(12.48)
                box_h = inch(3.68)
                scale = min(box_w / iw, box_h / ih)
                draw_w = int(iw * scale)
                draw_h = int(ih * scale)
                draw_x = (SLIDE_W - draw_w) // 2
                draw_y = inch(2.24)

                shapes.append(shape_picture(50, r_id, "PlotImg", draw_x, draw_y, draw_w, draw_h))

            # Bottom Dedicated Display LaTeX Equation + Quantitative Takeaway Box
            bot_p = [
                {
                    "text": spec.get("bottom_eq", ""),
                    "size": 11.5,
                    "bold": True,
                    "color": "0F172A",
                    "align": "c",
                    "math": True,
                    "space_after": 4,
                },
                {
                    "text": spec.get("bottom_note", ""),
                    "size": 11.2,
                    "bold": False,
                    "color": "1E3A8A",
                    "align": "c",
                    "space_after": 0,
                },
            ]
            shapes.append(
                shape_textbox(
                    55,
                    "BottomEqAndNote",
                    inch(0.42),
                    inch(5.98),
                    inch(12.48),
                    inch(1.10),
                    bot_p,
                    fill_hex="EFF6FF",
                    line_hex="60A5FA",
                    line_w=15875,
                    radius=12000,
                )
            )

        slide_xml_files[f"ppt/slides/slide{idx}.xml"] = build_slide_xml(shapes)

        rel_items = [
            '<Relationship Id="rIdLayout1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        ]
        for r_id, r_type, r_target in rels:
            rel_items.append(f'<Relationship Id="{r_id}" Type="{r_type}" Target="{r_target}"/>')
        slide_rels_files[f"ppt/slides/_rels/slide{idx}.xml.rels"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            + "\n".join(rel_items)
            + "\n</Relationships>"
        )

    content_types_slides = "\n".join(
        f'  <Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, total_slides + 1)
    )
    content_types_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
  <Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
{content_types_slides}
</Types>"""

    root_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""

    sld_id_entries = "\n".join(
        f'    <p:sldId id="{255 + i}" r:id="rIdSlide{i}"/>' for i in range(1, total_slides + 1)
    )
    presentation_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldMasterIdLst>
    <p:sldMasterId id="2147483648" r:id="rIdMaster1"/>
  </p:sldMasterIdLst>
  <p:sldIdLst>
{sld_id_entries}
  </p:sldIdLst>
  <p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>
  <p:notesSz cx="{SLIDE_H}" cy="{SLIDE_W}"/>
</p:presentation>"""

    pres_rels_entries = "\n".join(
        f'  <Relationship Id="rIdSlide{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        for i in range(1, total_slides + 1)
    )
    presentation_rels_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdMaster1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
  <Relationship Id="rIdTheme1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>
{pres_rels_entries}
</Relationships>"""

    slide_master_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
    </p:spTree>
  </p:cSld>
  <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
  <p:sldLayoutIdLst>
    <p:sldLayoutId id="2147483649" r:id="rIdLayout1"/>
  </p:sldLayoutIdLst>
</p:sldMaster>"""

    slide_master_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdLayout1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  <Relationship Id="rIdTheme1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>"""

    slide_layout_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">
  <p:cSld name="Blank">
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sldLayout>"""

    slide_layout_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdMaster1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>"""

    theme_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Office Theme">
  <a:themeElements>
    <a:clrScheme name="Office">
      <a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1>
      <a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1>
      <a:dk2><a:srgbClr val="1F497D"/></a:dk2>
      <a:lt2><a:srgbClr val="EEECE1"/></a:lt2>
      <a:accent1><a:srgbClr val="2563EB"/></a:accent1>
      <a:accent2><a:srgbClr val="DC2626"/></a:accent2>
      <a:accent3><a:srgbClr val="16A34A"/></a:accent3>
      <a:accent4><a:srgbClr val="7C3AED"/></a:accent4>
      <a:accent5><a:srgbClr val="0891B2"/></a:accent5>
      <a:accent6><a:srgbClr val="EA580C"/></a:accent6>
      <a:hlink><a:srgbClr val="0000FF"/></a:hlink>
      <a:folHlink><a:srgbClr val="800080"/></a:folHlink>
    </a:clrScheme>
    <a:fontScheme name="Office">
      <a:majorFont><a:latin typeface="Arial"/></a:majorFont>
      <a:minorFont><a:latin typeface="Arial"/></a:minorFont>
    </a:fontScheme>
    <a:fmtScheme name="Office">
      <a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>
      <a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>
      <a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>
      <a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>
    </a:fmtScheme>
  </a:themeElements>
</a:theme>"""

    os.makedirs(os.path.dirname(output_pptx_path), exist_ok=True)
    with zipfile.ZipFile(output_pptx_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", root_rels_xml)
        zf.writestr("ppt/presentation.xml", presentation_xml)
        zf.writestr("ppt/_rels/presentation.xml.rels", presentation_rels_xml)
        zf.writestr("ppt/slideMasters/slideMaster1.xml", slide_master_xml)
        zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", slide_master_rels_xml)
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", slide_layout_xml)
        zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", slide_layout_rels_xml)
        zf.writestr("ppt/theme/theme1.xml", theme_xml)

        for path_in_zip, xml_str in slide_xml_files.items():
            zf.writestr(path_in_zip, xml_str)
        for path_in_zip, xml_str in slide_rels_files.items():
            zf.writestr(path_in_zip, xml_str)
        for path_in_zip, local_file in media_files.items():
            zf.write(local_file, path_in_zip)

    print(f"Presentation successfully created at: {output_pptx_path}")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fig_folder = os.path.join(base, "results", "figures")
    out_pptx = os.path.join(base, "Signal_Processing_LLM_Biased_Consensus_Presentation.pptx")
    build_deck(out_pptx, fig_folder)
