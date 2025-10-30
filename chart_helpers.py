import io
import matplotlib.pyplot as plt
from PIL import Image
from logger import setup_logger

logger = setup_logger(__name__)

def generate_portfolio_chart(tokens: list):
    try:
        symbols = [t["symbol"] for t in tokens if t["usd_value"] > 0]
        values  = [t["usd_value"] for t in tokens if t["usd_value"] > 0]

        if len(values) < 2:
            logger.warning("Not enough meaningful token values to generate chart")
            return None

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.pie(values, labels=symbols, autopct="%1.1f%%", startangle=140, textprops={"fontsize":8})
        ax.set_title("Portfolio Composition")
        plt.tight_layout()

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", transparent=False)
        buf.seek(0)
        plt.close(fig)

        img = Image.open(buf)
        buf2 = io.BytesIO()
        img.save(buf2, format="PNG")
        buf2.seek(0)
        logger.info("Generated portfolio chart image")
        return buf2
    except Exception as e:
        logger.error(f"Failed to generate chart: {e}")
        return None
