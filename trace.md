# EWT Zero-Parameter Derivation & SI Conversion Trace

| ID | Layer | Status | Quantity | Formula | Value | Unit | Reference | Rel. Error [%] |
| :--- | :--- | :--- | :--- | :--- | ---: | :--- | ---: | ---: |
| Z01 | zero_param_geom | DERIVED | `A_pi` | `S_total / x^2 = 4*pi^3 + pi^2 + pi` | `1.370363038e+02` | 1 | — | — |
| Z02 | zero_param_geom | BCC_GEOMETRY | `eta_BCC` | `sqrt(3) * pi / 8` | `6.801747616e-01` | 1 | — | — |
| Z03 | zero_param_geom | BCC_GEOMETRY | `N_ideal` | `8 * pi^4` | `7.792727283e+02` | 1 | — | — |
| Z04 | zero_param_geom | DERIVED | `zeta` | `(1 - eta_BCC) / (eta_BCC * N_ideal)` | `6.033964371e-04` | 1 | — | — |
| Z05 | zero_param_geom | DERIVED | `N_geom` | `N_ideal * (1 - zeta)` | `7.788025179e+02` | 1 | — | — |
| Z06 | zero_param_geom | DERIVED | `eps_M` | `1 / (N_geom * pi^3)` | `4.141169769e-05` | 1 | — | — |
| Z07 | zero_param_geom | DERIVED | `alpha_inv_geom` | `A_pi - eps_M` | `1.370362624e+02` | 1 | `1.370360e+02` | 0.00019% |
| Z08 | zero_param_geom | DERIVED | `alpha_geom` | `1 / (A_pi - eps_M)` | `7.297338549e-03` | 1 | `7.297353e-03` | 0.00019% |
| Z09 | zero_param_geom | DERIVED | `g_v` | `root in (0, 1) of S_proj + e + (1 - g_v)*(sqrt(2)-1) = 2*e^2 / g_v` | `9.835944447e-01` | 1 | — | — |
| Z10 | zero_param_geom | DERIVED | `S_tot` | `S_proj + e + (1 - g_v)*(sqrt(2) - 1)` | `1.502459909e+01` | 1 | — | — |
| Z11 | zero_param_geom | DERIVED | `e_charge_natural` | `sqrt(alpha_geom) / (100 * S_tot)` | `5.685639967e-05` | 1 | — | — |
| Z12 | zero_param_geom | DERIVED | `C_Unif` | `1/K_WC + 1 + alpha_geom / (pi * L_p_geom)` | `1.102011617e+00` | 1 | — | — |
| Z13 | zero_param_geom | DERIVED | `X_eff` | `A_pi * 3 * K_WC * sqrt(2) / C_Unif` | `5.275768324e+03` | 1 | — | — |
| S01 | anchor_scale | INPUT | `e_charge` | `empirical amplitude anchor` | `1.602176634e-19` | m | — | — |
| S02 | anchor_scale | DERIVED | `q_P` | `e_charge / sqrt(alpha_geom)` | `1.875547839e-18` | m | — | — |
| S03 | anchor_scale | DERIVED | `r_nu` | `q_P * S_tot` | `2.817935436e-17` | m | — | — |
| S04 | anchor_scale | DERIVED | `r_e_from_nu` | `100 * r_nu` | `2.817935436e-15` | m | `2.817940e-15` | 0.00017% |
| S05 | anchor_scale | DERIVED | `lambda_l` | `[r_e^2 * sqrt(X_eff) / (alpha_geom * A_pi^4 * N_geom^3 * K_WC * (r_nu/(2e))^(3/2))]^2` | `1.616646407e-35` | m | `1.616200e-35` | 0.02762% |
| S06 | anchor_scale | DERIVED | `N_nu_statutory` | `(r_nu / (2 * lambda_l * e))^3` | `3.295904040e+52` | 1 | — | — |
| S07 | anchor_scale | DERIVED | `N_nu_eff` | `N_nu_statutory / X_eff` | `6.247249382e+48` | 1 | — | — |
| S08 | anchor_scale | DERIVED | `alpha_G_geom` | `alpha_geom / (A_pi^4 * N_geom^3 * K_WC * sqrt(N_nu_eff))` | `1.752651177e-45` | 1 | `1.751810e-45` | 0.04802% |
| S09 | anchor_scale | DERIVED | `alpha_G_pure_BCC` | `1 / (A_pi^5 * (1 - eps_M/A_pi) * N_geom^3 * K_WC * sqrt(N_nu_eff))` | `1.752651177e-45` | 1 | `1.751810e-45` | 0.04802% |
| SI01 | si_conversion | INPUT | `c0` | `space-time metric conversion` | `2.997924580e+08` | m/s | — | — |
| SI02 | si_conversion | INPUT | `m_e` | `mass-scale metric conversion` | `9.109383702e-31` | kg | — | — |
| SI03 | si_conversion | INPUT | `k_B` | `thermodynamic metric conversion` | `1.380649000e-23` | J/K | — | — |
| SI04 | si_conversion | DERIVED | `hbar_geom` | `(m_e * c0 * r_e) / alpha_geom` | `1.054573844e-34` | J s | — | — |
| SI05 | si_conversion | DERIVED | `G_Base` | `(c0^2 * r_e) / m_e` | `2.780252259e+32` | m^3 kg^-1 s^-2 | — | — |
| SI06 | si_conversion | DERIVED | `G_EWT` | `G_Base * [A_pi^4 * N_geom^3 * K_WC * sqrt(N_nu_eff)]^-1` | `6.677519976e-11` | m^3 kg^-1 s^-2 | `6.674305e-11` | 0.04817% |
| SI07 | si_conversion | DERIVED | `alpha_G_SI_check` | `(G_EWT * m_e^2) / (hbar_geom * c0)` | `1.752651177e-45` | 1 | `1.751810e-45` | 0.04802% |
| SI08 | si_conversion | DERIVED | `R_inf` | `alpha_geom^3 / (4 * pi * r_e)` | `1.097366832e+07` | m^-1 | `1.097373e+07` | 0.00058% |
| SI09 | si_conversion | DERIVED | `a0` | `r_e / alpha_geom^2` | `5.291792443e-11` | m | `5.291772e-11` | 0.00038% |
| SI10 | si_conversion | DERIVED | `lambda_C` | `(2 * pi * r_e) / alpha_geom` | `2.426314900e-12` | m | `2.426310e-12` | 0.00019% |
| SI11 | si_conversion | DERIVED | `T_P` | `(1 / k_B) * sqrt(hbar_geom * c0^5 / G_EWT)` | `1.416443887e+32` | K | — | — |
| SI12 | si_conversion | DERIVED | `R_H` | `lambda_l * (T_P / T_cmb)^2 / (32 * pi^2)` | `1.382520863e+26` | m | — | — |
| SI13 | si_conversion | DERIVED | `H_0` | `(c0 / R_H) * Mpc_m / 1000` | `6.691131336e+01` | km s^-1 Mpc^-1 | — | — |
| SI14 | si_conversion | DERIVED | `S_horizon` | `pi * (R_H / lambda_l)^2` | `2.297540510e+122` | 1 | — | — |
| SI15 | si_conversion | DERIVED | `Omega_gamma` | `rho_gamma / rho_crit` | `5.526213302e-05` | 1 | `5.402000e-05` | 2.29939% |
