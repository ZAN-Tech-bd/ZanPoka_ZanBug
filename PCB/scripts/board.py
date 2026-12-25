"""Single source for the Zan BeeBOT board: parts, connections, buying, prices.

Every other script reads this file. Pins are given by NAME for chips (names as in the symbol)
and by number for two-leg parts and plugs. Facts come from PCB/PARTS-VERIFICATION.md.

buy:  JLC  = placed by JLCPCB, no loading fee      FEE  = placed by JLCPCB, loading fee
      LCSC = LCSC parcel, soldered by hand         BD   = Bangladeshi shop, soldered by hand
      OPT  = pads only, nothing fitted             NONE = part of the PCB itself
"""

BDT = 123.0          # taka per US dollar, 2026-12-25
FEE_USD = 3.09       # JLCPCB loading fee per Extended line per order
ROBOTS = 5

PARTS = []           # dicts, in the order they are declared


def P(ref, block, sym, value, fp, nets, code=None, buy='JLC', usd=None, bdt=None, note=''):
    assert not any(p['ref'] == ref for p in PARTS), ref
    PARTS.append(dict(ref=ref, block=block, sym=sym, value=value, fp=fp, nets=nets, code=code,
                      buy=buy, usd=usd, bdt=bdt, note=note))


# --- fee-free resistors and capacitors: value -> (code, price at 5 robots) ----------------------
_R = {'1R': ('C22936', .0033), '330R': ('C23138', .002), '390R': ('C23151', .002), '240R': ('C23350', .002),
      '1k': ('C21190', .002), '2k': ('C22975', .002), '2.2k': ('C4190', .002), '2.4k': ('C22940', .002), '4.7k': ('C23162', .002),
      '5.1k': ('C23186', .002), '6.8k': ('C23212', .002), '10k': ('C25804', .002), '33k': ('C4216', .002),
      '47k': ('C25819', .002), '68k': ('C23231', .002), '82k': ('C23254', .002), '100k': ('C25803', .002),
      '120k': ('C25808', .002), '180k': ('C22827', .002), '470k': ('C23178', .002), '1M': ('C22935', .002)}
_C = {'22p': ('C1653', '0603', .004), '47p': ('C1671', '0603', .004), '1n': ('C1588', '0603', .004),
      '10n': ('C57112', '0603', .004), '100n': ('C14663', '0603', .0044), '1u': ('C15849', '0603', .0087),
      '2.2u': ('C23630', '0603', .010), '10u': ('C15850', '0805', .022), '22u': ('C45783', '0805', .0443)}
_VOLT = {'100n': '50V', '1u': '50V', '2.2u': '16V', '10u': '25V', '22u': '25V'}
FP_R = 'Resistor_SMD:R_0603_1608Metric'
FP_C = {'0603': 'Capacitor_SMD:C_0603_1608Metric', '0805': 'Capacitor_SMD:C_0805_2012Metric'}


def R(ref, block, value, a, b, note=''):
    P(ref, block, 'R', value, FP_R, {'1': a, '2': b}, *_R[value][:1], usd=_R[value][1], note=note)


def C(ref, block, value, a, b, note=''):
    code, size, usd = _C[value]
    v = value + (' ' + _VOLT[value] if value in _VOLT else '')
    P(ref, block, 'C', v, FP_C[size], {'1': a, '2': b}, code, usd=usd, note=note)


SCH = dict(sym='SCH', value='B5819W', fp='Diode_SMD:D_SOD-123', code='C8598', usd=.0235)
# on the cell wires: 2 uA leakage at most, a power Schottky would slowly unbalance the pack
LOWLEAK = dict(sym='SCH', value='BAT54W', fp='Diode_SMD:D_SOD-123', code='C7502705', usd=.0082)
XH = 'Connector_JST:JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical'

# === A. Pack input and protection ===============================================================
A = 'A Pack input and protection'
P('J1', A, 'CONN3', 'XH-3 battery', XH % (3, 3), {'1': 'BATN', '2': 'BATM', '3': 'BATP'}, 'C144394', 'LCSC', .0479,
  note='bottom side; 1 = pack minus, 2 = middle, 3 = pack plus')
P('Q1', A, 'PFET', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', {'G': 'Q1_G', 'S': 'VBAT', 'D': 'BATP'}, 'C15127', usd=.0788,
  note='blocks a reversed pack')
R('R1', A, '10k', 'Q1_G', 'BATN', 'to pack minus, not GND, so Q1 stays on when the protection opens')
P('U1', A, 'HY2120', 'HY2120-CB', 'Package_TO_SOT_SMD:SOT-23-6_Handsoldering',
  {'VSS': 'BATN', 'VDD': 'U1_VDD', 'VC': 'U1_VC', 'CS': 'U1_CS', 'OD': 'PROT_OD', 'OC': 'PROT_OC'}, 'C116509', 'LCSC', .248)
R('R2', A, '330R', 'VBAT', 'U1_VDD')
C('C1', A, '100n', 'U1_VDD', 'BATN')
R('R3', A, '330R', 'BATM', 'U1_VC')
C('C2', A, '100n', 'U1_VC', 'BATN')
P('D5', A, nets={'K': 'U1_VC', 'A': 'BATN'}, note='protects U1 from a reversed pack', **LOWLEAK)
R('R4', A, '2k', 'U1_CS', 'GND')
P('Q3', A, 'HJ8205', 'HJ8205', 'Package_TO_SOT_SMD:SOT-23-6',
  {'S1': 'BATN', 'G1': 'PROT_OD', 'S2': 'GND', 'G2': 'PROT_OC', 'D': 'PROT_D'}, 'C20069150', usd=.037)
P('Q2', A, 'NFET', '2N7002', 'Package_TO_SOT_SMD:SOT-23', {'G': 'PROT_OD', 'S': 'BATM', 'D': 'BATM_SW'}, 'C8545', usd=.0153,
  note='opens the middle wire together with the protection')

# === B. USB-C socket ============================================================================
B = 'B USB-C'
P('J5', B, 'USBC', 'TYPE-C-31-M-12', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
  {'VBUS': 'VBUS', 'GND': 'GND', 'SHIELD': 'GND', 'CC1': 'CC1', 'CC2': 'CC2', 'D+': 'USB_DP', 'D-': 'USB_DM',
   'SBU1': None, 'SBU2': None}, 'C165948', 'BD', bdt=11)
R('R17', B, '5.1k', 'CC1', 'GND')
R('R18', B, '5.1k', 'CC2', 'GND')
P('U10', B, 'SRV05', 'SRV05-4A', 'Package_TO_SOT_SMD:SOT-23-6',
  {'IO1': 'USB_DM', 'IO2': 'USB_DP', 'IO3': 'CC2', 'IO4': 'CC1', 'VP': None, 'VN': 'GND'}, 'C20615829', usd=.0482,
  note='VP stays open: on VBUS the data line would lock the motors, on 3V3 a dead robot would hold the CC pins down')
P('D1', B, 'ZEN', 'SMF5.0A', 'Diode_SMD:D_SOD-123F', {'K': 'VBUS', 'A': 'GND'}, 'C19077497', usd=.0282)
R('R16', B, '2.2k', 'VBUS', 'GND', 'empties VBUS after unplugging and absorbs the leakage of D4')
R('R19', B, '68k', 'VBUS', 'VBUS_DET')
R('R20', B, '100k', 'VBUS_DET', 'GND')
C('C12', B, '100n', 'VBUS_DET', 'GND')

# === C. Charger =================================================================================
D = 'C Charger'
C('C3', D, '10u', 'VBUS', 'GND')
P('L1', D, 'L', '2.2uH', 'Inductor_SMD:L_Changjiang_FXL0630', {'1': 'VBUS', '2': 'CHG_LX'}, 'C128686', 'BD', .0904, 9.52)
P('U2', D, 'IP2326', 'IP2326', 'Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.5x2.5mm',
  {'DM': None, 'DP': None, 'VSET': 'CHG_VSET', 'NTC': 'CHG_NTC', 'BAT_STAT': None, 'LED': 'CHG_LED',
   'TIME_SET': 'CHG_TIME', 'VIN_UVSET': None, 'VIN_OVSET': None, 'CON_SEL': None, 'ISET': 'CHG_ISET', 'EN': 'CHG_EN',
   'VIN': 'CHG_VIN', 'BST': 'CHG_BST', 'LX': 'CHG_LX', 'PGND': 'GND', 'VSYS': 'CHG_VSYS', 'VOUT': 'VBAT',
   'VBATM': 'CHG_BATM', 'VBAT_GND': 'GND', 'EP': 'GND'}, 'C2832094', 'FEE', .51)
C('C4', D, '100n', 'CHG_BST', 'CHG_LX')
R('R5', D, '1R', 'VBUS', 'CHG_VIN', 'two in parallel = 0.5 ohm')
R('R6', D, '1R', 'VBUS', 'CHG_VIN')
C('C5', D, '10u', 'CHG_VIN', 'GND')
R('R7', D, '100k', 'CHG_VIN', 'CHG_EN', 'always enabled')
C('C6', D, '22u', 'CHG_VSYS', 'GND')
C('C7', D, '22u', 'CHG_VSYS', 'GND')
C('C8', D, '10u', 'VBAT', 'GND')
C('C9', D, '10u', 'VBAT', 'GND')
P('R8', D, 'R', '120R 1206', 'Resistor_SMD:R_1206_3216Metric', {'1': 'BATM_SW', '2': 'CHG_BATM'}, 'C17909', usd=.0043,
  note='balancing current 35 mA')
C('C10', D, '100n', 'VBAT', 'CHG_BATM')
C('C11', D, '100n', 'CHG_BATM', 'GND')
P('D6', D, nets={'K': 'CHG_BATM', 'A': 'GND'}, note='keeps the middle input from going below GND', **LOWLEAK)
R('R9', D, '180k', 'CHG_ISET', 'GND', '0.5 A')
R('R10', D, '120k', 'CHG_TIME', 'GND', '12 h limit')
R('R11', D, '120k', 'CHG_VSET', 'GND', '8.3 V')
R('R12', D, '82k', 'CHG_NTC', 'GND', 'fit 51k here if no temperature bead is used')
P('RT1', D, 'NTC', '100k bead', 'zan_beebot:WIRE_2x2.54mm', {'1': 'CHG_NTC', '2': 'GND'}, None, 'BD', bdt=20,
  note='on wires, taped to the pack')
R('R13', D, '1k', 'CHG_LED', 'CHG_LEDA')
P('D7', D, 'LED', 'red 0603', 'LED_SMD:LED_0603_1608Metric', {'K': 'GND', 'A': 'CHG_LEDA'}, 'C2286', usd=.0076,
  note='on = charging, off = full, blinking = fault')
R('R14', D, '47k', 'CHG_LED', 'CHG_Q5B')
R('R61', D, '100k', 'CHG_LED', 'GND', 'a leak in U2 cannot fake "charging"')
P('Q5', D, 'NPN', 'MMBT3904', 'Package_TO_SOT_SMD:SOT-23', {'B': 'CHG_Q5B', 'E': 'GND', 'C': 'CHG_STAT'}, 'C20526', usd=.0103)
R('R15', D, '100k', 'CHG_STAT', '3V3')

# === D. Supplies ================================================================================
E = 'D Supplies'
P('U3', E, 'TPS54331', 'TPS54331DR', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
  {'BOOT': 'BUCK_BOOT', 'VIN': 'VBAT', 'EN': 'PWR_EN', 'SS': 'BUCK_SS', 'VSENSE': 'BUCK_FB', 'COMP': 'BUCK_COMP',
   'GND': 'GND', 'PH': 'BUCK_PH'}, 'C9865', usd=.28)
C('C13', E, '10u', 'VBAT', 'GND')
C('C14', E, '100n', 'VBAT', 'GND')
C('C15', E, '100n', 'BUCK_BOOT', 'BUCK_PH')
P('D2', E, 'SCH', 'SS34', 'Diode_SMD:D_SMA', {'K': 'BUCK_PH', 'A': 'GND'}, 'C8678', usd=.0342)
P('L2', E, 'L', '10uH', 'Inductor_SMD:L_Changjiang_FXL0630', {'1': 'BUCK_PH', '2': '4V1'}, 'C128692', 'LCSC', .0885)
C('C16', E, '22u', '4V1', 'GND')
C('C17', E, '22u', '4V1', 'GND')
C('C18', E, '22u', '4V1', 'GND')
R('R21', E, '10k', '4V1', 'BUCK_FB', '0.8 V x (1 + 10/2.4) = 4.13 V')
R('R22', E, '2.4k', 'BUCK_FB', 'GND')
R('R23', E, '33k', 'BUCK_COMP', 'BUCK_RC')
C('C19', E, '1n', 'BUCK_RC', 'GND')
C('C20', E, '47p', 'BUCK_COMP', 'GND')
C('C21', E, '10n', 'BUCK_SS', 'GND', 'slow start 4 ms')
C('C22', E, '10n', 'PWR_EN', 'GND', 'keeps noise out of the switch line')
P('SW1', E, 'SPDT', 'POWER', 'Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02', {'A': 'GND', 'B': 'PWR_EN', 'C': None, 'SH': 'GND'},
  'C22435661', 'LCSC', .028, note='shorts EN to GND = off')
P('D3', E, nets={'K': 'V_OR', 'A': '4V1'}, **SCH)
P('D4', E, nets={'K': 'V_OR', 'A': 'VBUS'}, note='USB alone can run the electronics', **SCH)
P('U4', E, 'ME6211', 'ME6211C33M5G', 'Package_TO_SOT_SMD:SOT-23-5_HandSoldering',
  {'V_{IN}': 'V_OR', 'CE': 'V_OR', 'V_{SS}': 'GND', 'NC': None, 'V_{OUT}': '3V3'}, 'C82942', 'BD', .054, 10)
C('C23', E, '10u', 'V_OR', 'GND')
C('C24', E, '10u', '3V3', 'GND')
P('Q6', E, 'PFET', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', {'G': 'SW3V3_N', 'S': '3V3', 'D': '3V3_SW'}, 'C15127', usd=.0788,
  note='turns off encoders and microphone in sleep')
R('R38', E, '100k', '3V3', 'SW3V3_N')
C('C31', E, '100n', '3V3_SW', 'GND')

# === E. Motors and encoders =====================================================================
M = 'E Motors'
P('U6', M, 'HR8833', 'HR8833MTER', 'zan_beebot:eTSSOP-16_4.4x5mm_P0.65mm_EP3.0x2.3mm_HandHole',
  {'nSLEEP': 'M_SLEEP', 'AOUT1': 'ML_A', 'AISEN': 'ML_SNS', 'AOUT2': 'ML_B', 'BOUT2': 'MR_B', 'BISEN': 'MR_SNS',
   'BOUT1': 'MR_A', 'nFAULT': None, 'BIN1': 'M_BIN1', 'BIN2': 'M_BIN2', 'VCP': 'M_VCP', 'VM': 'VBAT', 'GND': 'GND',
   'VINT': 'M_VINT', 'AIN2': 'M_AIN2', 'AIN1': 'M_AIN1', 'EP': 'GND'}, 'C128666', 'LCSC', .361)
C('C25', M, '10u', 'VBAT', 'GND')
C('C26', M, '100n', 'VBAT', 'GND')
C('C27', M, '22u', 'VBAT', 'GND')
C('C28', M, '22u', 'VBAT', 'GND')
C('C29', M, '10n', 'M_VCP', 'VBAT')
C('C30', M, '2.2u', 'M_VINT', 'GND')
for i, ref in enumerate(('R24', 'R25', 'R26', 'R27')):
    R(ref, M, '1R', 'ML_SNS', 'GND', 'four in parallel = 0.25 ohm, limit 0.8 A' if i == 0 else '')
for i, ref in enumerate(('R28', 'R29', 'R30', 'R31')):
    R(ref, M, '1R', 'MR_SNS', 'GND', 'four in parallel = 0.25 ohm, limit 0.8 A' if i == 0 else '')
R('R32', M, '10k', 'M_SLEEP_IO', 'M_SLEEP')
R('R33', M, '100k', 'M_SLEEP', 'GND', 'motors off until the firmware asks')
P('Q4', M, 'NFET', '2N7002', 'Package_TO_SOT_SMD:SOT-23', {'G': 'VBUS', 'S': 'GND', 'D': 'M_SLEEP'}, 'C8545', usd=.0153,
  note='USB plugged in = motors locked off')
P('J2', M, 'CONN6', 'XH-6 left motor', XH % (6, 6),
  {'1': 'ML_A', '2': '3V3_SW', '3': 'ENC_LA', '4': 'ENC_LB', '5': 'GND', '6': 'ML_B'}, 'C144397', 'LCSC', .0916,
  note='bottom side; red, black, yellow, green, blue, white')
P('J3', M, 'CONN6', 'XH-6 right motor', XH % (6, 6),
  {'1': 'MR_A', '2': '3V3_SW', '3': 'ENC_RA', '4': 'ENC_RB', '5': 'GND', '6': 'MR_B'}, 'C144397', 'LCSC', .0916,
  note='bottom side; red, black, yellow, green, blue, white')
R('R34', M, '10k', '3V3_SW', 'ENC_LA')
R('R35', M, '10k', '3V3_SW', 'ENC_LB')
R('R36', M, '10k', '3V3_SW', 'ENC_RA')
R('R37', M, '10k', '3V3_SW', 'ENC_RB')

# === F. Speaker amplifier =======================================================================
F = 'F Speaker'
P('U5', F, 'NS4168', 'NS4168', 'zan_beebot:eSOP-8_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_HandHole',
  {'CTRL': 'AMP_CTRL', 'LRCLK': 'AMP_LRCK', 'BCLK': 'AMP_BCLK', 'SDATA': 'AMP_DATA', 'VoN': 'SPK_N', 'VDD': '4V1',
   'GND': 'GND', 'VoP': 'SPK_P', 'EP': 'GND'}, 'C910588', 'LCSC', .703)
C('C32', F, '22u', '4V1', 'GND')
C('C33', F, '1u', '4V1', 'GND')
R('R39', F, '330R', 'I2S_BCLK', 'AMP_BCLK', 'also protects when the amplifier has no supply')
R('R40', F, '330R', 'I2S_LRCK', 'AMP_LRCK')
R('R41', F, '330R', 'I2S_DATA', 'AMP_DATA')
R('R42', F, '4.7k', 'AMP_CTRL_IO', 'AMP_CTRL')
R('R43', F, '100k', 'AMP_CTRL', 'GND', 'silent until the firmware asks')
P('SW2', F, 'SPDT', 'SOUND', 'Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02', {'A': 'GND', 'B': 'AMP_CTRL', 'C': None, 'SH': 'GND'},
  'C22435661', 'LCSC', .028, note='shorts CTRL to GND = silent')
P('J4', F, 'CONN2', 'XH-2 speaker', XH % (2, 2), {'1': 'SPK_P', '2': 'SPK_N'}, 'C158012', 'LCSC', .0371, note='bottom side')

# === G. Microphone ==============================================================================
G = 'G Microphone'
R('R44', G, '1k', '3V3_SW', 'MIC_V')
C('C34', G, '10u', 'MIC_V', 'GND')
R('R45', G, '2.2k', 'MIC_V', 'MIC_P')
P('MK1', G, 'MIC', 'electret', 'zan_beebot:MIC_Electret_D9.7mm', {'+': 'MIC_P', '-': 'GND'}, None, 'BD', bdt=20)
C('C35', G, '100n', 'MIC_P', 'MIC_C')
R('R46', G, '6.8k', 'MIC_C', 'MIC_INN')
R('R47', G, '1M', 'MIC_INN', 'MIC_OUT', 'gain 1M / (6.8k + 2.2k) = 111')
C('C36', G, '22p', 'MIC_INN', 'MIC_OUT')
R('R48', G, '100k', 'MIC_V', 'MIC_BIAS')
R('R49', G, '100k', 'MIC_BIAS', 'GND')
C('C37', G, '1u', 'MIC_BIAS', 'GND')
P('U9', G, 'LMV321', 'LMV321IDBVR', 'Package_TO_SOT_SMD:SOT-23-5',
  {'+': 'MIC_BIAS', '-': 'MIC_INN', '~': 'MIC_OUT', 'V+': '3V3_SW', 'V-': 'GND'}, 'C7972', usd=.1125)
C('C38', G, '100n', '3V3_SW', 'GND')
R('R50', G, '1k', 'MIC_OUT', 'MIC_ADC')
C('C39', G, '10n', 'MIC_ADC', 'GND')

# === H. Microcontroller and memory ==============================================================
H = 'H Microcontroller and memory'
GPIO = {   # GPIO number -> net (section 4 of WIRING-PLAN.md)
    0: 'FL_CS', 1: 'BATM_ADC', 2: 'BTN_FWD', 3: 'VBAT_ADC', 4: 'SW3V3_N', 5: 'CHG_STAT', 6: 'VBUS_DET', 7: 'ENC_RA',
    15: 'ENC_RB', 16: 'BTN_GO', 17: 'BTN_RIGHT', 18: 'BTN_PAUSE', 8: 'BTN_BACK', 9: 'MIC_ADC', 10: 'BTN_CLEAR',
    11: 'BTN_LEFT', 12: 'ENC_LA', 13: 'ENC_LB', 14: 'M_AIN1', 21: 'M_AIN2', 47: 'M_BIN2', 48: 'M_BIN1',
    45: 'M_SLEEP_IO', 46: 'AMP_CTRL_IO', 35: 'I2S_DATA', 36: 'I2S_BCLK', 37: 'I2S_LRCK', 38: 'FL_DO', 39: 'FL_CLK',
    40: 'FL_DI', 41: 'EYE_G', 42: 'EYE_R'}
P('U8', H, 'S3', 'ESP32-S3-WROOM-1-N8R2', 'zan_beebot:ESP32-S3-WROOM-1_5mm',
  dict({'IO%d' % n: net for n, net in GPIO.items()}, **{'USB_D-': 'USB_DM', 'USB_D+': 'USB_DP', 'TXD0': 'TXD0',
       'RXD0': 'RXD0', 'EN': 'EN', '3V3': '3V3', 'GND': 'GND'}), 'C2913204', 'BD', bdt=475)
C('C40', H, '10u', '3V3', 'GND')
C('C41', H, '100n', '3V3', 'GND')
R('R51', H, '10k', '3V3', 'EN')
C('C42', H, '1u', 'EN', 'GND')
P('U7', H, 'W25Q', 'W25Q128JVSIQ', 'Package_SO:SOIC-8_5.3x5.3mm_P1.27mm',
  {'~{CS}': 'FL_CS', 'CLK': 'FL_CLK', 'DI/IO_{0}': 'FL_DI', 'DO/IO_{1}': 'FL_DO', '~{WP}/IO_{2}': 'FL_IO2',
   '~{HOLD}/~{RESET}/IO_{3}': 'FL_IO3', 'VCC': '3V3', 'GND': 'GND'}, 'C97521', usd=2.092)
R('R62', H, '10k', '3V3', 'FL_IO2', 'this version has pins 3 and 7 enabled as data pins (p.17), so no direct tie')
R('R63', H, '10k', '3V3', 'FL_IO3')
C('C43', H, '100n', '3V3', 'GND')
R('R52', H, '10k', '3V3', 'FL_CS', 'also keeps IO0 high for normal start')
R('R53', H, '1M', 'VBAT', 'VBAT_ADC')
R('R54', H, '470k', 'VBAT_ADC', 'GND', '8.4 V reads 2.69 V')
C('C44', H, '100n', 'VBAT_ADC', 'GND')
R('R55', H, '1M', 'BATM_SW', 'BATM_ADC')
R('R56', H, '1M', 'BATM_ADC', 'GND', '4.2 V reads 2.1 V; outside 1.4 to 2.15 V = no valid pack')
C('C45', H, '100n', 'BATM_ADC', 'GND')

# === I. Buttons and eyes ========================================================================
K = 'I Buttons and eyes'
for ref, name in (('S1', 'FWD'), ('S2', 'BACK'), ('S3', 'LEFT'), ('S4', 'RIGHT'), ('S5', 'GO'), ('S6', 'PAUSE'), ('S7', 'CLEAR')):
    P(ref, K, 'BTN', name, 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', {'1': 'BTN_' + name, '2': 'GND'}, 'C318884', usd=.0196)
for ref, val, code, usd, net in (('D8', 'red 0805', 'C84256', .0133, 'EYE_RL'), ('D9', 'green 0805', 'C2297', .0163, 'EYE_GL'),
                                 ('D11', 'red 0805', 'C84256', .0133, 'EYE_RR'), ('D10', 'green 0805', 'C2297', .0163, 'EYE_GR')):
    P(ref, K, 'LED', val, 'LED_SMD:LED_0805_2012Metric', {'K': net, 'A': 'V_OR'}, code, usd=usd,
      note={'D8': 'left eye', 'D9': 'left eye', 'D10': 'right eye', 'D11': 'right eye'}[ref])
R('R57', K, '390R', 'EYE_RL', 'EYE_R')
R('R59', K, '240R', 'EYE_GL', 'EYE_G')
R('R58', K, '390R', 'EYE_RR', 'EYE_R')
R('R60', K, '240R', 'EYE_GR', 'EYE_G')
P('J6', K, 'CONN4', 'XH-4 eyes on wires', XH % (4, 4), {'1': 'V_OR', '2': 'EYE_R', '3': 'EYE_G', '4': 'GND'}, None, 'OPT',
  note='holes only; each LED on wires needs its own 330 ohm')

# === J. Test pads and holes =====================================================================
T = 'J Test pads and holes'
for ref, net in (('TP1', 'EN'), ('TP2', 'FL_CS'), ('TP3', 'TXD0'), ('TP4', 'RXD0'), ('TP5', '3V3'), ('TP6', 'GND'),
                 ('TP7', 'VBAT'), ('TP8', '4V1'), ('TP9', 'BATN')):
    P(ref, T, 'TP', {'FL_CS': 'IO0'}.get(net, net), 'TestPoint:TestPoint_Pad_D1.5mm', {'1': net}, None, 'NONE')
for ref in ('H1', 'H2', 'H3', 'H4'):
    P(ref, T, 'HOLE', 'M3', 'MountingHole:MountingHole_3.2mm_M3', {}, None, 'NONE')

# Nets that feed a chip's supply pin through a passive part, so KiCad cannot see the source.
FLAGS = {'GND': 'reference', 'VBAT': 'from Q1 and the charger', 'BATN': 'pack minus', 'U1_VDD': 'through R2',
         'V_OR': 'through D3, D4', '4V1': 'through L2', '3V3_SW': 'through Q6', 'CHG_VIN': 'through R5, R6'}

# Current each net must carry, in amps (sets copper width). Not listed = signal.
AMPS = {'BATP': 2.5, 'BATN': 2.5, 'PROT_D': 2.5, 'VBAT': 2.5, 'VBUS': 1.2, 'CHG_LX': 1.9, 'CHG_VSYS': 1.0, 'BUCK_PH': 1.5,
        '4V1': 1.2, 'V_OR': 0.4, '3V3': 0.4, 'ML_A': 0.96, 'ML_B': 0.96, 'MR_A': 0.96, 'MR_B': 0.96, 'ML_SNS': 0.96,
        'MR_SNS': 0.96, 'SPK_P': 0.8, 'SPK_N': 0.8, 'CHG_VIN': 0.1, '3V3_SW': 0.05}


def by_ref():
    return {p['ref']: p for p in PARTS}


def nets():
    """net -> [(ref, pin name)]"""
    out = {}
    for p in PARTS:
        for pin, net in p['nets'].items():
            if net:
                out.setdefault(net, []).append((p['ref'], pin))
    return out


if __name__ == '__main__':
    n = nets()
    single = [k for k, v in n.items() if len(v) < 2 and not (k == 'GND')]
    print(len(PARTS), 'parts,', len(n), 'nets')
    print('nets with one pin:', single or 'none')
    used = sorted(GPIO)
    print('GPIO used:', len(used), '+ USB 2 + serial 2 =', len(used) + 4)
    dup = [x for x in GPIO.values() if list(GPIO.values()).count(x) > 1]
    print('double-used GPIO nets:', dup or 'none')
