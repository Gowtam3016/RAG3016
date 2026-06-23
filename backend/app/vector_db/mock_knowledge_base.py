"""
Mock knowledge base of NI + Endaq products.

This stands in for the real pipeline:
  Firecrawl scrape -> chunk -> Voyage embed -> Qdrant upsert

To go live: implement app/scraper/firecrawl_scraper.py and
app/vector_db/qdrant_client.py, then set USE_MOCK_VECTOR_DB=False.
Each entry below already follows the metadata schema required by
DocumentMetadata, so swapping in real data is a drop-in replacement.
"""
from app.core.config import settings

PRODUCTS = [
    {
        "product_name": "NI cDAQ-9189",
        "source": "NI",
        "category": "DAQ Hardware",
        "image_url": "https://www.ni.com/images/cDAQ-9189.png",
        "url": "https://www.ni.com/en-us/shop/hardware/products/cdaq-chassis.html",
        "text": (
            "NI CompactDAQ 9189 is an 8-slot Ethernet chassis for high-channel-count "
            "vibration, sound, and dynamic signal acquisition. Supports simultaneous "
            "sampling up to 102.4 kS/s/ch, operates in extended temperature range "
            "-40 to 70 C, and integrates with NI-DAQmx and LabVIEW for real-time "
            "predictive maintenance pipelines."
        ),
        "doc_type": "product_page",
        "features": ["high-temperature operation", "real-time acquisition",
                     "vibration monitoring", "Ethernet connectivity", "8-slot chassis"],
    },
    {
        "product_name": "NI 9234",
        "source": "NI",
        "category": "DAQ Hardware",
        "image_url": "https://www.ni.com/images/NI-9234.png",
        "url": "https://www.ni.com/en-us/shop/hardware/products/c-series-sound-and-vibration-input-module.html",
        "text": (
            "NI 9234 is a 4-channel dynamic signal acquisition module optimized for "
            "vibration and acoustic measurements, with IEPE signal conditioning for "
            "accelerometers, 51.2 kS/s/ch sample rate, and built-in anti-aliasing "
            "filters. Common in industrial machinery condition monitoring."
        ),
        "doc_type": "datasheet",
        "features": ["IEPE accelerometer support", "vibration monitoring",
                     "anti-aliasing filter", "4-channel"],
    },
    {
        "product_name": "Endaq S3 Sensor",
        "source": "Endaq",
        "category": "Sensor",
        "image_url": "https://endaq.com/images/S3.png",
        "url": "https://endaq.com/collections/endaq-s-series-sensors",
        "text": (
            "Endaq S3 is a standalone vibration and shock data logger with 16g/100g/"
            "200g triaxial accelerometer ranges, onboard pressure/humidity/light/"
            "temperature sensing, rated for industrial environments up to 85 C, and "
            "supports long-duration autonomous logging for predictive maintenance "
            "without external wiring."
        ),
        "doc_type": "product_page",
        "features": ["wireless logging", "high-temperature operation",
                     "vibration monitoring", "predictive maintenance", "triaxial accelerometer"],
    },
    {
        "product_name": "Endaq Vibe",
        "source": "Endaq",
        "category": "Data Logger",
        "image_url": "https://endaq.com/images/vibe.png",
        "url": "https://endaq.com/collections/endaq-vibe",
        "text": (
            "Endaq Vibe is a compact industrial vibration data logger designed for "
            "continuous condition-based monitoring on rotating machinery, with cloud "
            "sync, configurable alert thresholds, and a battery life of up to 1 year "
            "in always-on logging mode."
        ),
        "doc_type": "product_page",
        "features": ["continuous monitoring", "cloud sync", "rotating machinery",
                     "alert thresholds", "long battery life"],
    },
    {
        "product_name": "NI LabVIEW",
        "source": "NI",
        "category": "Software",
        "image_url": "https://www.ni.com/images/labview.png",
        "url": "https://www.ni.com/en-us/shop/labview.html",
        "text": (
            "LabVIEW is a graphical programming environment for building real-time "
            "data acquisition, analysis, and predictive maintenance applications, "
            "with native integration to NI CompactDAQ and CompactRIO hardware and "
            "built-in signal processing and machine learning toolkits."
        ),
        "doc_type": "product_page",
        "features": ["real-time analysis", "predictive maintenance",
                     "hardware integration", "signal processing"],
    },
    {
        "product_name": "NI 9223",
        "source": "NI",
        "category": "DAQ Hardware",
        "image_url": "https://www.ni.com/images/NI-9223.png",
        "url": "https://www.ni.com/en-us/shop/hardware/products/c-series-voltage-input-module.html",
        "text": (
            "NI 9223 is a 4-channel, 1 MS/s simultaneous-sampling analog input module "
            "for high-speed transient capture, suitable for power electronics and "
            "fast mechanical event monitoring rather than continuous low-frequency "
            "vibration trending."
        ),
        "doc_type": "datasheet",
        "features": ["high-speed sampling", "transient capture", "4-channel"],
    },
]


def get_all_products():
    snapshot_date = settings.CURRENT_SNAPSHOT_DATE
    out = []
    for i, p in enumerate(PRODUCTS):
        out.append({
            **p,
            "chunk_id": f"chunk_{i:04d}",
            "snapshot_date": snapshot_date,
            "last_scraped": snapshot_date,
        })
    return out
