import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from io import BytesIO
import os
from datetime import datetime

st.set_page_config(page_title="Final yr project", layout="wide")
st.markdown("<h1 style='text-align:center;color:#C2185B;'>👗 Customize Blouse Pattern Generation </h1>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

st.sidebar.title("📏 Measurement Guide")
st.sidebar.markdown("""
- **Waist:** Around smallest part of stomach  
- **Full Length:** Shoulder to blouse end  
- **Shoulder:** Neck to shoulder end (one side)  
- **Sleeve Length:** Shoulder to sleeve end  
- **Sleeve Round:** Around upper arm  
- **Mid Bust:** Slightly above fullest bust area  
- **Upper Bust:** Above bust, under arms  
- **Lower Bust:** Just below bust  
- **Armhole Width:** Front to back across chest  
- **Seam Allowance:** Extra cloth for stitching  
**NOTE: Stand straight, keep tape flat, don’t pull tight.**
""")

st.header("📝 Enter Measurements (cm)")
col1, col2 = st.columns(2)
with col1:
    name = st.text_input("Enter Customer Name")
    waist = st.number_input("Waist", value=0.0)
    full_length = st.number_input("Full Length", value=0.0)
    shoulder = st.number_input("Shoulder", value=0.0)
    sleeve_length = st.number_input("Sleeve Length", value=0.0)
    sleeve_round = st.number_input("Sleeve Round", value=0.0)
with col2:
    mid_bust = st.number_input("Mid Bust", value=0.0)
    upper_bust = st.number_input("Upper Bust", value=0.0)
    lower_bust = st.number_input("Lower Bust", value=0.0)
    armhole_width = st.number_input("Armhole Width", value=0.0)
    seam = st.number_input("Seam Allowance", value=1.5)

blouse_type = st.selectbox(
    "Blouse Type",
    ["Simple Blouse","Princess Cut","Boat Neck","Sweetheart Neck","V Neck"]
)

sweet_depth = 6.0
if blouse_type=="Sweetheart Neck":
    sweet_depth = st.slider("Sweetheart Depth (cm)", 3.0, 18.0, 8.0)

v_depth_value = 6.0
if blouse_type=="V Neck":
    v_depth_value = st.slider("V Neck Depth (cm)", 3.0, 20.0, 8.0)

def predict_body_type(mid_bust, waist):
    diff = mid_bust - waist
    if diff > 15:
        return "Hourglass"
    elif waist > mid_bust + 10:
        return "Apple"
    elif diff < -10:
        return "Pear"
    elif abs(diff) <= 8:
        return "Rectangle"
    else:
        return "Inverted Triangle"
def fabric_estimation():
    base = (full_length + sleeve_length + 10)/100
    if blouse_type=="Princess Cut": base+=0.3
    if blouse_type=="Sweetheart Neck": base+=0.15
    return round(base,2)

def cubic_bezier(p0,p1,p2,p3,n=400):
    t = np.linspace(0,1,n)
    x = (1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t**2*p2[0] + t**3*p3[0]
    y = (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t**2*p2[1] + t**3*p3[1]
    return x, y

def base_axes(title, width=6, height=8):
    fig, ax = plt.subplots(figsize=(width,height))
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.grid(True, linestyle="--", linewidth=0.3)
    ax.set_title(title, fontsize=16, weight="bold")
    return fig, ax

def draw_darts(ax, start_x, width, start_y, end_y, num_darts=2):
    spacing = width / (num_darts + 1)
    dart_w = width * 0.05
    for i in range(1, num_darts+1):
        x = start_x + i*spacing
        ax.plot([x-dart_w/2, x+dart_w/2], [start_y, end_y], 'green', linewidth=2, linestyle="--")
        ax.plot([x-dart_w/2, x+dart_w/2], [start_y, end_y], 'green', linewidth=2)

def draw_front(scale=2.5):
    fig, ax = base_axes("FRONT (On Fold)")
    bust_w = ((mid_bust+2)/4)*scale
    arm_depth = (mid_bust/4+2)*scale
    neck_w = (mid_bust/12)*scale
    neck_d = (mid_bust/6)*scale
    shoulder_drop = 1.5*scale
    fl = full_length*scale

    ax.plot([0,0],[0,fl],'black',linewidth=3)
    ax.plot([bust_w,bust_w],[0,fl],'black',linewidth=2)
    ax.plot([0,bust_w],[fl,fl],'black',linewidth=2)
    ax.plot([neck_w, shoulder/2*scale],[0,shoulder_drop],'black',linewidth=2)

    p0 = (bust_w, arm_depth)
    p1 = (bust_w-5*scale, arm_depth*0.6)
    p2 = (shoulder/2*scale+3*scale, arm_depth*0.3)
    p3 = (shoulder/2*scale, shoulder_drop)
    x, y = cubic_bezier(p0,p1,p2,p3)
    ax.plot(x,y,linewidth=3)

    if blouse_type=="Sweetheart Neck":
        p0=(0,neck_d)
        p1=(neck_w*0.3,sweet_depth*scale/2)
        p2=(neck_w*0.7,sweet_depth*scale/2)
        p3=(neck_w,0)
        nx, ny = cubic_bezier(p0,p1,p2,p3)
        ax.plot(nx, ny, linewidth=3, color="red")

    elif blouse_type=="Boat Neck":
        p0=(0,neck_d/3)
        p1=(neck_w*0.5,neck_d/3 -0.5)
        p2=(neck_w*1.5,neck_d/3 -0.5)
        p3=(neck_w*2,neck_d/3)
        nx, ny = cubic_bezier(p0,p1,p2,p3)
        ax.plot(nx, ny, linewidth=3, color="red")

    elif blouse_type == "V Neck":
        v_depth = v_depth_value * scale
        p0 = (neck_w, 0)
        p1 = (neck_w*0.5, v_depth*0.3)
        p2 = (neck_w*0.2, v_depth*0.8)
        p3 = (0, v_depth)
        vx, vy = cubic_bezier(p0, p1, p2, p3)
        ax.plot(vx, vy, color="red", linewidth=3)
    
    else:
        p0=(0,neck_d)
        p1=(neck_w/3, neck_d/2)
        p2=(neck_w*0.7, neck_d/4)
        p3=(neck_w,0)
        nx, ny = cubic_bezier(p0,p1,p2,p3)
        ax.plot(nx, ny, linewidth=3, color="red")

    draw_darts(ax, start_x=0, width=bust_w, start_y=arm_depth, end_y=fl, num_darts=3)
    return fig

def draw_back(scale=2.5):
    fig, ax = base_axes("BACK (On Fold)")
    bust_w = (mid_bust/4)*scale
    arm_depth = (mid_bust/4+1)*scale
    neck_w = (mid_bust/12)*scale
    neck_d = 2*scale
    shoulder_drop = 1*scale
    fl = full_length*scale
    ax.plot([0,0],[0,fl],'black',linewidth=3)
    ax.plot([bust_w,bust_w],[0,fl],'black',linewidth=2)
    ax.plot([0,bust_w],[fl,fl],'black',linewidth=2)

    p0 = (bust_w, arm_depth)
    p1 = (bust_w-4*scale, arm_depth*0.7)
    p2 = (shoulder/2*scale+2*scale, arm_depth*0.2)
    p3 = (shoulder/2*scale, shoulder_drop)
    x, y = cubic_bezier(p0,p1,p2,p3)
    ax.plot(x,y,linewidth=3)

    p0 = (0,neck_d)
    p1 = (neck_w/2, neck_d/2)
    p2 = (neck_w, neck_d/4)
    p3 = (neck_w,0)
    nx, ny = cubic_bezier(p0,p1,p2,p3)
    ax.plot(nx, ny, linewidth=3, color="red")

    draw_darts(ax, start_x=0, width=bust_w, start_y=fl*0.3, end_y=fl, num_darts=2)
    return fig

def draw_sleeve(scale=2.5):
    fig, ax = base_axes("SLEEVE")
    sleeve_w = (sleeve_round/2)*scale
    cap_height = (sleeve_round/4 +3)*scale
    sl = sleeve_length*scale
    p0=(0,cap_height)
    p1=(sleeve_w*0.25,0)
    p2=(sleeve_w*0.75,0)
    p3=(sleeve_w,cap_height)
    x, y = cubic_bezier(p0,p1,p2,p3)
    ax.plot(x,y,linewidth=3)
    ax.plot([0,0],[cap_height, sl],'black',linewidth=2)
    ax.plot([sleeve_w,sleeve_w],[cap_height, sl],'black',linewidth=2)
    ax.plot([0,sleeve_w],[sl,sl],'black',linewidth=2)
    return fig

def draw_yoke(scale=2.5):
    if blouse_type=="Princess Cut": return None
    fig, ax = base_axes("YOKE (On Fold)")
    yoke_depth = (upper_bust/6)*scale
    yoke_width = (mid_bust/4)*scale
    ax.plot([0,0],[0,yoke_depth],'black',linewidth=3)
    ax.plot([yoke_width,yoke_width],[0,yoke_depth],'black',linewidth=2)
    ax.plot([0,yoke_width],[yoke_depth,yoke_depth],'black',linewidth=2)
    p0=(0,yoke_depth)
    p1=(yoke_width*0.3,yoke_depth+2*scale)
    p2=(yoke_width*0.7,yoke_depth+2*scale)
    p3=(yoke_width,yoke_depth)
    x, y = cubic_bezier(p0,p1,p2,p3)
    ax.plot(x,y,linewidth=3)
    return fig

if st.button("🚀 Display & Generate Patterns"):
    # Predict body type and fabric
    body_type = predict_body_type(mid_bust, waist)
    fabric_needed = fabric_estimation()
    st.success(f"Predicted Body Type: {body_type}")
    st.info(f"Estimated Fabric Required: {fabric_needed} meters")

    st.pyplot(draw_front())
    st.pyplot(draw_back())
    st.pyplot(draw_sleeve())
    yoke_fig = draw_yoke()
    if yoke_fig: st.pyplot(yoke_fig)

    timestamp = datetime.now().strftime("%Y/%m/%d_%H:%M:%S")
    pdf_filename = f"Blouse_Pattern{timestamp}.pdf"
    buffer = BytesIO()
    with PdfPages(buffer) as pdf:
        pdf.savefig(draw_front())
        pdf.savefig(draw_back())
        pdf.savefig(draw_sleeve())
        if yoke_fig: pdf.savefig(yoke_fig)
    st.download_button("📥 Download the Pattern", buffer.getvalue(), pdf_filename, "application/pdf")

    # Save CSV with timestamp & PDF filename
    data = {
        "Timestamp": [timestamp],
        "Name": [name], 
        "Waist": [waist],
        "Full Length": [full_length],
        "Shoulder": [shoulder],
        "Sleeve Length": [sleeve_length],
        "Sleeve Round": [sleeve_round],
        "Mid Bust": [mid_bust],
        "Upper Bust": [upper_bust],
        "Lower Bust": [lower_bust],
        "Armhole Width": [armhole_width],
        "Seam Allowance": [seam],
        "Blouse Type": [blouse_type],
        "Sweetheart Depth": [sweet_depth if blouse_type=="Sweetheart Neck" else None],
        "V Neck Depth": [v_depth_value if blouse_type=="V Neck" else None], 
        "Predicted Body Type": [body_type],
        "PDF Filename": [pdf_filename]
    }

    df = pd.DataFrame(data)
    file_path = "user_inputs.csv"
    if os.path.exists(file_path):
        df.to_csv(file_path, mode='a', index=False, header=False)
    else:
        df.to_csv(file_path, index=False)
    st.success(f"Measurements and body type saved to {file_path}")
