import streamlit as st
import cv2
import numpy as np
import easyocr
import pandas as pd
import re

st.set_page_config(page_title="Auto-Balloon Tool", layout="wide")
st.title("📐 Engineering Drawing Auto-Ballooner")

@st.cache_resource
def load_ocr():
    return easyocr.Reader(['en'], gpu=False)

reader = load_ocr()

uploaded_file = st.file_uploader("Upload a Drawing (PNG or JPG)", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, 1)
    annotated_img = img.copy()

    with st.spinner("Scanning drawing for dimensions..."):
        results = reader.readtext(img)

    inspection_data = []
    balloon_num = 1

    for (bbox, text, prob) in results:
        if re.search(r'\d', text) and prob > 0.4:
            (top_left, top_right, bottom_right, bottom_left) = bbox
            x = int(top_left[0])
            y = int(top_left[1]) - 15
            y = max(y, 20)

            cv2.circle(annotated_img, (x, y), 16, (0, 0, 255), -1)
            cv2.putText(annotated_img, str(balloon_num), (x - 10, y + 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            inspection_data.append({"Balloon #": balloon_num, "Detected Dimension": text})
            balloon_num += 1

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("Ballooned Drawing")
        st.image(cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB), use_container_width=True)
    
    with col2:
        st.subheader("Inspection Sheet")
        df = pd.DataFrame(inspection_data)
        st.dataframe(df, use_container_width=True)
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV for Excel", csv, "inspection_sheet.csv", "text/csv")
