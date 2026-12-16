
from collections import Counter


def get_detection_summary(records):
    """Summarize saved detection observations."""

    if not records:
        return "No detection records are available yet."

    total_observations = len(records)
    total_objects = sum(
        record.get("total_objects", 0) for record in records
    )

    class_counts = Counter()

    for record in records:
        for detection in record.get("detections", []):
            class_counts[detection["class"]] += 1

    summary = (
        f"You have {total_observations} saved observations "
        f"containing {total_objects} detected objects."
    )

    if class_counts:
        summary += "\nMost detected categories:\n"

        for name, count in class_counts.most_common(5):
            summary += f"- {name}: {count}\n"

    return summary


def chatbot_response(user_message, records):
    """Generate a response to a marine pollution question."""

    message = user_message.lower().strip()

    if not message:
        return "Please enter a question."

    if any(word in message for word in ["hello", "hi", "hey"]):
        return (
            "Hello! I am OceanWatch Assistant. "
            "Ask me about marine pollution or your detection records."
        )

    if any(word in message for word in [
        "record", "observation", "detected", "statistics", "count"
    ]):
        return get_detection_summary(records)

    if "plastic" in message:
        return (
            "Marine plastic pollution occurs when plastic waste enters "
            "oceans, seas, and other aquatic environments. "
            "It can harm marine organisms through ingestion, entanglement, "
            "and habitat damage. Detection systems can help identify "
            "visible debris in images."
        )

    if any(word in message for word in ["yolo", "model", "detection"]):
        return (
            "OceanWatch uses a YOLOv8 object detection model to identify "
            "marine debris in uploaded images. It returns detected "
            "object classes and confidence scores."
        )

    if any(word in message for word in ["solution", "prevent", "reduce"]):
        return (
            "Marine plastic pollution can be reduced through proper waste "
            "disposal, recycling, reduced single-use plastic consumption, "
            "better waste management, and regular marine clean-up efforts."
        )

    if any(word in message for word in ["map", "location", "gps"]):
        return (
            "The pollution map displays saved observation locations. "
            "Locations can come from image GPS metadata or manual "
            "latitude and longitude entry."
        )

    return (
        "I can help with marine plastic pollution, YOLO detection, "
        "GPS locations, maps, and your saved observation statistics. "
        "Please try asking about one of these topics."
    )
