from dataclasses import dataclass


@dataclass(frozen=True)
class Column:
    key: str
    header: str
    group: str
    attribute: str | None
    kind: str = "text"
    unit: str = ""
    meaning: str = ""


def text(key, header, group, attribute, meaning=""):
    return Column(key, header, group, attribute, "text", "", meaning)


def number(key, header, group, attribute, unit="", meaning=""):
    return Column(key, header, group, attribute, "number", unit, meaning)


def range_low(key, header, group, attribute, unit, meaning=""):
    return Column(key, header, group, attribute, "low", unit, meaning)


def range_high(key, header, group, attribute, unit, meaning=""):
    return Column(key, header, group, attribute, "high", unit, meaning)


def derived(key, header, group, meaning):
    return Column(key, header, group, None, "derived", "", meaning)


IDENTITY = "Identity"
PERFORMANCE = "AI performance"
COMPUTE = "Compute"
MEMORY = "Memory & storage"
POWER = "Power"
THERMAL = "Thermal & environment"
IO = "I/O & connectivity"
MECHANICAL = "Mechanical"
SOFTWARE = "Software & compliance"
SOURCE = "Source"

COLUMNS: list[Column] = [
    derived("product", "Product", IDENTITY, "Datasheet title. Partner systems are prefixed with the manufacturer when the title does not name it."),
    text("manufacturer", "Manufacturer", IDENTITY, "Manufacturer", "From the Manufacturer row. NVIDIA first-party datasheets have no such row, so NVIDIA is filled in from the platform."),
    text("product_type", "Product type", IDENTITY, "Device Type", "System-on-Module, Developer Kit or Board Kit from the Device Type row. Datasheets without that row but with a Manufacturer row are partner systems."),
    text("product_line", "Product line", IDENTITY, "Product Line"),
    text("platform", "Platform", IDENTITY, "Compute Platforms"),
    text("module_family", "Module family", IDENTITY, "Compute Module Families", "The Jetson/IGX module family the product is or uses."),
    text("built_on_module", "Built on module", IDENTITY, "Compute Modules", "Exact module inside a partner system, when stated."),
    text("lifecycle", "Lifecycle", IDENTITY, "Lifecycle Status"),

    number("ai_tops", "AI performance (TOPS)", PERFORMANCE, "Max AI Performance (TOPS)", "TOPS", "Peak INT8 TOPS as stated. Not always comparable: some datasheets quote sparse, some dense (see AI performance basis)."),
    number("ai_tops_super", "AI performance, Super mode (TOPS)", PERFORMANCE, "Max AI Performance, Super mode (TOPS)", "TOPS", "Peak TOPS with the higher-power Super mode enabled."),
    text("ai_tops_basis", "AI performance basis", PERFORMANCE, "AI Performance Basis", "How the TOPS figure was measured, when stated."),
    number("fp32_tflops", "FP32 (TFLOPS)", PERFORMANCE, "Max FP32 TFLOPS", "TFLOPS"),
    number("fp32_tflops_super", "FP32, Super mode (TFLOPS)", PERFORMANCE, "Max FP32 TFLOPS, Super mode", "TFLOPS"),
    number("fp4_tflops", "FP4 AI performance (TFLOPS)", PERFORMANCE, "Max FP4 AI Performance (TFLOPS)", "TFLOPS", "Blackwell-generation (Thor) figure. Not comparable with INT8 TOPS."),

    text("gpu_architecture", "GPU architecture", COMPUTE, "GPU Architecture"),
    number("cuda_cores", "GPU CUDA cores", COMPUTE, "GPU CUDA Cores"),
    number("tensor_cores", "Tensor cores", COMPUTE, "Tensor Cores"),
    number("cpu_cores", "CPU cores", COMPUTE, "CPU Cores"),
    number("nvdla_engines", "NVDLA engines", COMPUTE, "NVDLA Engines", meaning="Deep-learning accelerator engines. 0 means none, not unknown."),

    number("memory_gb", "Memory (GB)", MEMORY, "Memory", "GB"),
    text("memory_type", "Memory type", MEMORY, "Memory Type"),
    number("memory_bandwidth_gbps", "Memory bandwidth (GB/s)", MEMORY, "Memory Bandwidth (GB/s)", "GB/s"),
    number("memory_bandwidth_super_gbps", "Memory bandwidth, Super mode (GB/s)", MEMORY, "Memory Bandwidth, Super mode (GB/s)", "GB/s"),
    number("storage_gb", "Onboard storage (GB)", MEMORY, "Onboard Storage", "GB"),
    number("drive_bays", "2.5-inch drive bays", MEMORY, '2.5" Drive Bays'),

    range_low("power_min_w", "Power envelope min (W)", POWER, "Power Envelope", "W", "Lowest configurable module power mode."),
    range_high("power_max_w", "Power envelope max (W)", POWER, "Power Envelope", "W", "Highest standard module power mode."),
    range_high("power_super_max_w", "Power envelope max, Super mode (W)", POWER, "Power Envelope, Super mode", "W"),
    number("max_power_consumption_w", "Max power consumption (W)", POWER, "Max Power Consumption", "W", "Whole-system figure, used by partner systems and kits instead of a power envelope."),
    range_low("input_voltage_min_v", "Input voltage min (V)", POWER, "Power Input", "V"),
    range_high("input_voltage_max_v", "Input voltage max (V)", POWER, "Power Input", "V"),
    text("poe_standard", "PoE standard", POWER, "PoE Standard"),
    number("poe_budget_w", "PoE total budget (W)", POWER, "PoE Total Power Budget (W)", "W"),

    number("operating_temp_min_c", "Operating temp min (°C)", THERMAL, "Min Operating Temp (device)", "°C", "Ambient operating range of the whole device."),
    number("operating_temp_max_c", "Operating temp max (°C)", THERMAL, "Max Operating Temp (device)", "°C", "Ambient operating range of the whole device."),
    number("module_junction_max_c", "Module max junction temp (°C)", THERMAL, "Module Max Junction Temperature", "°C", "Chip temperature limit for a bare module, not an ambient rating."),
    number("module_ttp_max_c", "Module max TTP temp (°C)", THERMAL, "Module Max TTP Temperature", "°C", "Thermal transfer plate limit for a bare module, not an ambient rating."),
    text("temp_condition", "Operating temp condition", THERMAL, "Operating Temp Condition"),
    text("cooling", "Cooling", THERMAL, "Cooling"),
    text("humidity", "Humidity rating", THERMAL, "Humidity Rating"),
    text("ip_rating", "IP rating", THERMAL, "IP Rating"),

    number("ethernet_ports", "Ethernet ports", IO, "Ethernet Ports"),
    Column("max_ethernet_gbps", "Max Ethernet speed (Gbps)", IO, "Max Ethernet Speed", "speed", "Gbps"),
    number("sfp_ports", "SFP/QSFP ports", IO, "SFP/QSFP Ports"),
    text("poe", "PoE", IO, "PoE"),
    number("poe_ports", "PoE ports", IO, "PoE Port Count"),
    number("usb_ports", "USB ports", IO, "USB Ports"),
    text("can_bus", "CAN bus", IO, "CAN Bus"),
    number("can_ports", "CAN ports", IO, "CAN Port Count"),
    text("serial_com", "Serial COM", IO, "Serial COM"),
    number("serial_ports", "Serial ports", IO, "Serial Port Count"),
    text("m2_slot", "M.2 slot", IO, "M.2 Slot"),
    number("m2_slots", "M.2 slots", IO, "M.2 Slot Count"),
    text("m2_slot_types", "M.2 slot keys / sizes", IO, "M.2 Slots (Key / Size)"),
    text("mini_pcie", "mini-PCIe", IO, "mPCIe"),
    number("mini_pcie_slots", "mini-PCIe slots", IO, "Mini-PCIe Slot Count"),
    number("pcie_max_gen", "PCIe max generation", IO, "PCIe Max Generation"),
    number("mipi_camera_inputs", "MIPI camera inputs", IO, "MIPI Camera Inputs"),
    number("gmsl_camera_inputs", "GMSL camera inputs", IO, "GMSL Camera Inputs"),
    text("digital_io", "Digital I/O", IO, "Digital IO"),
    number("digital_io_channels", "Digital I/O channels", IO, "Digital I/O Channels (Total)"),
    number("digital_inputs", "Digital inputs", IO, "Digital Input Channels"),
    number("digital_outputs", "Digital outputs", IO, "Digital Output Channels"),
    text("hdmi", "HDMI", IO, "HDMI"),
    text("displayport", "DisplayPort", IO, "DisplayPort"),
    text("wifi_bluetooth", "Wi-Fi / Bluetooth", IO, "WiFi/Bluetooth"),
    text("cellular", "Cellular", IO, "Cellular"),
    text("sim_slot", "SIM slot", IO, "SIM Slot"),
    text("sd_card", "SD/TF card", IO, "SD/TF Card"),

    text("form_factor", "Form factor", MECHANICAL, "Form Factor"),
    text("dimensions", "Dimensions", MECHANICAL, "Dimensions"),
    number("weight_g", "Weight (g)", MECHANICAL, "Weight", "g"),
    text("mounting", "Mounting", MECHANICAL, "Mounting Type"),
    text("shock_rating", "Shock rating", MECHANICAL, "Shock Rating"),
    text("vibration_rating", "Vibration rating", MECHANICAL, "Vibration Rating"),

    text("software", "Software / SDK", SOFTWARE, "SDK Support"),
    text("certifications", "Certifications", SOFTWARE, "Certifications"),
    text("application_domains", "Application domains", SOFTWARE, "Application Domains"),
    text("marketplace", "Marketplace listings", SOFTWARE, "Marketplace Listings"),
    text("partner_programs", "Partner programs", SOFTWARE, "Partner Programs"),

    derived("summary", "Datasheet summary", SOURCE, "The one-paragraph description under the datasheet title, as written. Marketing text: the table values above take priority."),
    derived("source_file", "Source datasheet", SOURCE, "PDF the row was extracted from."),
    derived("source_pages", "Source pages", SOURCE, "Pages the values came from. Each cell's exact page is in its comment and in the Specs sheet."),
]

COLUMNS_BY_KEY = {column.key: column for column in COLUMNS}
