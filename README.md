<div align="center">
  <a href="https://dkolhe21.github.io/DK.SOC_21/">
    <img src="./assets/banner/hero-silicon-lab.svg" alt="Silicon x Intelligence — Durgesh Kolhe, Hardware + AI Engineer, cyber-silicon banner with orange HDL cat" width="100%" />
  </a>

  <p>
    <a href="https://github.com/dkolhe21"><img src="https://img.shields.io/badge/GitHub-@dkolhe21-0B0F17?style=for-the-badge&logo=github&logoColor=55DDF5&labelColor=101C2B" alt="GitHub profile @dkolhe21" /></a>
    <a href="https://dkolhe21.github.io/DK.SOC_21/"><img src="https://img.shields.io/badge/Portfolio-DK.SOC__21-0B0F17?style=for-the-badge&logo=googlechrome&logoColor=FF9B42&labelColor=101C2B" alt="Silicon Portfolio Website" /></a>
    <a href="https://www.linkedin.com/in/durgesh-kolhe-8293022b7/"><img src="https://img.shields.io/badge/LinkedIn-Durgesh_Kolhe-0B0F17?style=for-the-badge&logo=linkedin&logoColor=55DDF5&labelColor=101C2B" alt="LinkedIn profile for Durgesh Kolhe" /></a>
  </p>
</div>

<img src="./assets/banner/circuit-divider.svg" alt="Animated circuit divider" width="100%" />

## About // Engineering Profile

I enjoy working at the intersection of **computer architecture**, **digital design**, and **AI hardware** — from processor RTL to FPGA-based acceleration and efficient inference.

- **Background:** B.E. in Electronics & Telecommunication (Class of 2026), K.K. Wagh College of Engineering & Research, SPPU
- **Languages:** English · Hindi · Marathi
- **Current Focus:**
  - *Hands-on:* RTL Design (`Verilog` / `SystemVerilog`), `RISC-V` Processor Architecture, `FPGA` Prototyping (`Zynq-7020`), `OpenLane` / `Sky130` RTL-to-GDSII, Hardware-oriented `INT8` Inference
  - *Active Exploration:* `NoC` Mesh Interconnects, Cache Coherence (`MESI`), `SVA` & `PyUVM` Verification

<img src="./assets/banner/header-projects.svg" alt="01 Featured Silicon and Hardware Builds" width="100%" />

<table>
  <tr>
    <td width="260" align="center" valign="middle">
      <img src="./assets/cats/project-trinity-rv32.svg" alt="Trinity-RV32 RISC-V 3-stage pipeline cat illustration" width="230" />
    </td>
    <td valign="top">
      <h3>1. Trinity-RV32 &nbsp;<code>RISC-V</code> <code>RTL-to-GDSII</code></h3>
      <p>
        <strong>3-stage RV32I processor</strong> (<code>IF</code> → <code>ID/EX</code> → <code>MEM/WB</code>) integrated with the Efabless Caravel wrapper and hardened through the OpenLane flow on the <strong>Sky130 PDK</strong>.
      </p>
      <ul>
        <li><strong>Memory:</strong> 4 KB SRAM (2 KB instruction memory + 2 KB data memory)</li>
        <li><strong>Verification:</strong> 37/37 RISC-V compliance tests passed</li>
        <li><strong>Physical Implementation:</strong> GDSII generated (not fabricated); ~6.16 / 6.25 mm² core/macro area; 9.25 ns reported slack; 100 MHz safe operating target (~120 MHz theoretical)</li>
      </ul>
      <p>
        <a href="https://github.com/dkolhe21/Trinity-RV32"><strong>→ View Repository (dkolhe21/Trinity-RV32)</strong></a>
      </p>
    </td>
  </tr>
  <tr>
    <td width="260" align="center" valign="middle">
      <img src="./assets/cats/project-tiny-ai.svg" alt="Tiny AI on FPGA cat illustration with INT8 tensor grid" width="230" />
    </td>
    <td valign="top">
      <h3>2. Tiny AI / FPGA Accelerator &nbsp;<code>AI Hardware</code> <code>Zynq-7020</code></h3>
      <p>
        Hardware-oriented neural inference experimentation on the <strong>Zynq-7000 (Zynq-7020)</strong> family using a <strong>PYNQ</strong> workflow.
      </p>
      <ul>
        <li><strong>Implemented / Experimented:</strong> Tiny transformer (~390K parameters), INT8-oriented hardware datapath, hardwired FSM-based RTL control</li>
        <li><strong>Architectural Exploration (Concept / Study):</strong> 16×16 MAC array (256 INT8 MACs/cycle), 128-bit microcoded ISA, BRAM-based KV cache, GQA, RoPE, SwiGLU, and RMSNorm</li>
      </ul>
      <p>
        <em>Repository link pending — placeholder until public repo URL is assigned.</em>
      </p>
    </td>
  </tr>
  <tr>
    <td width="260" align="center" valign="middle">
      <img src="./assets/cats/project-noc-mesh.svg" alt="NoC Multi-tile 2x2 mesh architecture cat illustration" width="230" />
    </td>
    <td valign="top">
      <h3>3. NoC / Multi-tile SoC &nbsp;<code>SoC Architecture</code> <code>Interconnect</code></h3>
      <p>
        Ongoing architecture and RTL design work exploring scalable on-chip interconnects for multi-tile systems.
      </p>
      <ul>
        <li><strong>Current Emulation:</strong> 2×2 mesh topology with 5-port (North / South / East / West / Local) router structure</li>
        <li><strong>Ongoing Study &amp; Direction:</strong> Parametric N×N mesh scaling, 4×4 mesh evaluation, MESI cache-coherence protocol study, and write-back vs. write-through policy exploration</li>
      </ul>
      <p>
        <em>Repository link pending — placeholder until public repo URL is assigned.</em>
      </p>
    </td>
  </tr>
</table>

<img src="./assets/banner/header-stack.svg" alt="02 Silicon Stack and EDA Toolchain" width="100%" />

<table>
  <tr>
    <td align="center" width="25%">
      <img src="./assets/cats/cat-verilog.svg" alt="Orange Verilog HDL cat" width="60" /><br/>
      <strong>HDL / RTL</strong><br/>
      <img src="https://img.shields.io/badge/Verilog-FF9B42?style=flat-square&logoColor=0B0F17" alt="Verilog" />
      <img src="https://img.shields.io/badge/SystemVerilog-FF9B42?style=flat-square&logoColor=0B0F17" alt="SystemVerilog" />
      <img src="https://img.shields.io/badge/RTL_Design-FF9B42?style=flat-square&logoColor=0B0F17" alt="RTL Design" />
    </td>
    <td align="center" width="25%">
      <img src="./assets/cats/cat-python.svg" alt="Cyan Python AI cat" width="60" /><br/>
      <strong>Programming</strong><br/>
      <img src="https://img.shields.io/badge/Python-55DDF5?style=flat-square&logo=python&logoColor=0B0F17" alt="Python" />
      <img src="https://img.shields.io/badge/C-101C2B?style=flat-square&logo=c&logoColor=55DDF5" alt="C" />
      <img src="https://img.shields.io/badge/C++-101C2B?style=flat-square&logo=cplusplus&logoColor=55DDF5" alt="C++" />
    </td>
    <td align="center" width="25%">
      <img src="./assets/cats/cat-systemverilog.svg" alt="Orange SystemVerilog verification cat" width="60" /><br/>
      <strong>EDA &amp; Silicon</strong><br/>
      <img src="https://img.shields.io/badge/Vivado-101C2B?style=flat-square&logoColor=55DDF5" alt="Vivado" />
      <img src="https://img.shields.io/badge/Yosys-101C2B?style=flat-square&logoColor=55DDF5" alt="Yosys" />
      <img src="https://img.shields.io/badge/OpenLane-101C2B?style=flat-square&logoColor=55DDF5" alt="OpenLane" />
      <img src="https://img.shields.io/badge/Sky130-101C2B?style=flat-square&logoColor=FF9B42" alt="Sky130" />
    </td>
    <td align="center" width="25%">
      <img src="./assets/cats/cat-cpp.svg" alt="Steel C and C++ cat" width="60" /><br/>
      <strong>Verification &amp; Env</strong><br/>
      <img src="https://img.shields.io/badge/Cocotb-101C2B?style=flat-square&logoColor=55DDF5" alt="Cocotb" />
      <img src="https://img.shields.io/badge/Linux-101C2B?style=flat-square&logo=linux&logoColor=E8EDF4" alt="Linux" />
      <img src="https://img.shields.io/badge/Git-101C2B?style=flat-square&logo=git&logoColor=FF9B42" alt="Git" />
      <img src="https://img.shields.io/badge/Bash-101C2B?style=flat-square&logo=gnubash&logoColor=55DDF5" alt="Bash" />
    </td>
  </tr>
</table>

> **Architecture Domains:** `RISC-V` · `FPGA` · `SoC` · `NoC` · `AI Acceleration` · `Computer Architecture`  
> **Exploring:** `SVA` (SystemVerilog Assertions) · `PyUVM`

<img src="./assets/banner/header-telemetry.svg" alt="03 GitHub Telemetry and Evolving Lab Cat" width="100%" />

<div align="center">
  <img src="./assets/cats/growing-code-cat.svg" alt="Growing code cat mascot driven by public GitHub commit count" width="100%" />
</div>

<br/>

<div align="center">
  <table>
    <tr>
      <td align="center">
        <img src="https://github-readme-stats.vercel.app/api?username=dkolhe21&show_icons=true&bg_color=0B0F17&title_color=55DDF5&icon_color=FF9B42&text_color=E8EDF4&border_color=1E354E&hide_border=false" alt="GitHub Stats for dkolhe21" height="165" />
      </td>
      <td align="center">
        <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=dkolhe21&layout=compact&bg_color=0B0F17&title_color=55DDF5&text_color=E8EDF4&border_color=1E354E&hide_border=false" alt="Top Languages in dkolhe21 repositories" height="165" />
      </td>
    </tr>
  </table>
  <p>
    <img src="https://github-readme-streak-stats.herokuapp.com/?user=dkolhe21&background=0B0F17&border=1E354E&stroke=1E354E&ring=FF9B42&fire=FF9B42&currStreakNum=E8EDF4&sideNums=E8EDF4&currStreakLabel=55DDF5&sideLabels=8B98A8&dates=8B98A8" alt="GitHub Contribution Streak for dkolhe21" />
  </p>
  <p>
    <sub><em>Note: GitHub language statistics reflect public repository file composition and do not directly measure engineering proficiency.</em></sub>
  </p>
</div>

<img src="./assets/banner/circuit-divider.svg" alt="Animated circuit divider" width="100%" />

<div align="center">
  <strong>Durgesh Kolhe</strong> · Hardware + AI Engineer<br/>
  <a href="https://github.com/dkolhe21">GitHub</a> ·
  <a href="https://dkolhe21.github.io/DK.SOC_21/">Silicon Portfolio</a> ·
  <a href="https://www.linkedin.com/in/durgesh-kolhe-8293022b7/">LinkedIn</a>
</div>
