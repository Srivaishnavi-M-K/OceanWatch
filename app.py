
import streamlit as st
import pandas as pd
import folium

from streamlit_folium import st_folium

from modules.detection import load_model, detect_objects
from modules.database import (
    initialize_database,
    save_observation,
    get_all_observations
)
from modules.mapping import (
    extract_gps,
    validate_coordinates
)
from modules.chatbot import chatbot_response


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="OceanWatch - Marine Pollution Monitor",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 OceanWatch")
st.subheader("Marine Plastic Pollution Detection and Monitoring")

st.write(
    "An AI-powered platform for detecting marine debris "
    "and visualizing recorded observation locations."
)

st.divider()


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

initialize_database()


# --------------------------------------------------
# MODEL LOADING
# --------------------------------------------------

@st.cache_resource
def get_yolo_model():
    return load_model()


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

detection_tab, map_tab, records_tab, chatbot_tab = st.tabs([
    "🔍 Detection",
    "🗺️ Pollution Map",
    "📊 Records",
    "🤖 AI Assistant"
])


# ==================================================
# 1. DETECTION SECTION
# ==================================================


with detection_tab:

    st.header("Marine Debris Detection")

    st.write(
        "Upload an underwater image to identify marine debris "
        "using the trained YOLOv8 model."
    )

    uploaded_image = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png"]
    )

    confidence = st.slider(
        "Detection confidence threshold",
        min_value=0.10,
        max_value=0.90,
        value=0.25,
        step=0.05
    )

    if uploaded_image is not None:

        st.image(
            uploaded_image,
            caption="Uploaded underwater image",
            use_container_width=True
        )

        latitude, longitude = extract_gps(uploaded_image)

        st.subheader("Observation Location")

        if latitude is not None and longitude is not None:

            st.success("GPS coordinates found in image metadata.")

            st.write(f"Latitude: {latitude:.6f}")
            st.write(f"Longitude: {longitude:.6f}")

            use_gps = st.checkbox(
                "Use extracted GPS coordinates",
                value=True
            )

        else:

            st.info(
                "No GPS metadata found. Enter the observation "
                "coordinates manually."
            )

            use_gps = False

        manual_latitude = None
        manual_longitude = None

        if not use_gps:

            col1, col2 = st.columns(2)

            with col1:
                manual_latitude = st.number_input(
                    "Latitude",
                    min_value=-90.0,
                    max_value=90.0,
                    value=0.0,
                    format="%.6f"
                )

            with col2:
                manual_longitude = st.number_input(
                    "Longitude",
                    min_value=-180.0,
                    max_value=180.0,
                    value=0.0,
                    format="%.6f"
                )

        # Initialize session state
        if "detection_result" not in st.session_state:
            st.session_state.detection_result = None

        # Detection button
        if st.button(
            "Run Detection and Save Observation",
            type="primary"
        ):

            if use_gps:
                final_latitude = latitude
                final_longitude = longitude
            else:
                final_latitude = manual_latitude
                final_longitude = manual_longitude

            if not validate_coordinates(final_latitude, final_longitude):
                st.error("Please enter valid coordinates.")

            else:
                try:
                    with st.spinner("Loading YOLOv8 model and detecting debris..."):

                        model = get_yolo_model()
                        uploaded_image.seek(0)

                        annotated_image, detections = detect_objects(
                            model,
                            uploaded_image,
                            confidence
                        )

                    observation_id = save_observation(
                        uploaded_image.name,
                        final_latitude,
                        final_longitude,
                        detections
                    )

                    st.session_state.detection_result = {
                        "image": annotated_image,
                        "detections": detections,
                        "observation_id": observation_id
                    }

                except FileNotFoundError as error:
                    st.error(str(error))

                except Exception as error:
                    st.error(f"An error occurred during detection: {error}")


        # Display results outside the button
        if st.session_state.detection_result is not None:

            result = st.session_state.detection_result

            st.success("Detection completed and observation saved!")

            st.subheader("Detection Result")

            st.image(
                result["image"],
                caption="YOLOv8 detection output",
                use_container_width=True
            )

            detections = result["detections"]

            st.metric("Total detected objects", len(detections))

            if detections:
                detection_df = pd.DataFrame(detections)
                st.dataframe(detection_df, use_container_width=True)
            else:
                st.info("No objects were detected at the selected confidence threshold.")

            st.success(
                f"Observation #{result['observation_id']} saved successfully!"
            )


# ==================================================
# 2. POLLUTION MAP SECTION
# ==================================================

with map_tab:

    st.header("Marine Pollution Observation Map")

    records = get_all_observations()

    mapped_records = [
        record for record in records
        if record["latitude"] is not None
        and record["longitude"] is not None
    ]

    if mapped_records:

        average_latitude = sum(
            record["latitude"] for record in mapped_records
        ) / len(mapped_records)

        average_longitude = sum(
            record["longitude"] for record in mapped_records
        ) / len(mapped_records)

        pollution_map = folium.Map(
            location=[
                average_latitude,
                average_longitude
            ],
            zoom_start=4
        )

        for record in mapped_records:

            detection_names = ", ".join(
                item["class"]
                for item in record["detections"]
            )

            popup_text = (
                f"Observation ID: {record['id']}<br>"
                f"Image: {record['image_name']}<br>"
                f"Objects detected: {record['total_objects']}<br>"
                f"Detections: {detection_names}"
            )

            folium.Marker(
                location=[
                    record["latitude"],
                    record["longitude"]
                ],
                popup=folium.Popup(
                    popup_text,
                    max_width=300
                ),
                tooltip=f"Observation #{record['id']}",
                icon=folium.Icon(
                    color="blue",
                    icon="info-sign"
                )
            ).add_to(pollution_map)

        st_folium(
            pollution_map,
            width=None,
            height=550,
            use_container_width=True
        )

        st.success(
            f"{len(mapped_records)} observation locations displayed."
        )

    else:

        st.info(
            "No geolocated observations are available yet. "
            "Run a detection with GPS or manual coordinates first."
        )


# ==================================================
# 3. RECORDS SECTION
# ==================================================

with records_tab:

    st.header("Saved Observation Records")

    records = get_all_observations()

    if records:

        total_observations = len(records)

        total_objects = sum(
            record["total_objects"] for record in records
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Total observations",
            total_observations
        )

        col2.metric(
            "Total detected objects",
            total_objects
        )

        table_data = []

        for record in records:

            detected_classes = ", ".join(
                item["class"]
                for item in record["detections"]
            )

            table_data.append({
                "ID": record["id"],
                "Date and Time": record["timestamp"],
                "Image": record["image_name"],
                "Latitude": record["latitude"],
                "Longitude": record["longitude"],
                "Objects": record["total_objects"],
                "Detected Classes": detected_classes
            })

        records_df = pd.DataFrame(table_data)

        st.dataframe(
            records_df,
            use_container_width=True
        )

    else:

        st.info(
            "No observations have been saved yet."
        )


# ==================================================
# 4. AI ASSISTANT SECTION
# ==================================================

with chatbot_tab:

    st.header("OceanWatch AI Assistant")

    st.write(
        "Ask questions about marine pollution, YOLOv8 detection, "
        "observation locations, and your saved records."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_message = st.chat_input(
        "Ask something about marine pollution..."
    )

    if user_message:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_message
        })

        records = get_all_observations()

        response = chatbot_response(
            user_message,
            records
        )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "OceanWatch | YOLOv8-based Marine Debris Detection "
    "and Observation Monitoring"
)
