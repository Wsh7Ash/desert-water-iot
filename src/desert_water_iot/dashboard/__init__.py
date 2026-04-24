"""Streamlit dashboard for Desert Water-IoT Monitoring Framework."""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime


def create_dashboard():
    st.set_page_config(page_title="Desert Water-IoT Monitor", layout="wide")

    st.title("🏜️ Desert Water-IoT Monitoring Framework")
    st.markdown("Real-time water monitoring, leak detection, and hydroponics optimization for desert environments")

    # Sidebar
    st.sidebar.header("⚙️ Configuration")
    region = st.sidebar.selectbox(
        "Region",
        ["jordan_valley", "amman", "riyadh", "jeddah", "dubai", "doha", "kuwait_city"],
    )
    simulate = st.sidebar.checkbox("Use Simulated Data", value=True)

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["💧 Water Monitor", "🔍 Leak Detection", "🌱 Hydroponics", "🛰️ Satellite Data"])

    with tab1:
        st.header("Water Sensor Monitor")
        if st.button("📊 Read All Sensors", key="read_sensors"):
            from desert_water_iot.core.monitor import WaterMonitor
            monitor = WaterMonitor(simulate=simulate)
            data = monitor.read_all()

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Flow Rate", f"{data.flow_rate:.1f} L/min")
            col2.metric("Pressure", f"{data.pressure:.2f} bar")
            col3.metric("pH", f"{data.ph:.2f}")
            col4.metric("EC", f"{data.ec:.2f} mS/cm")

            col5, col6, col7, col8 = st.columns(4)
            col5.metric("Temperature", f"{data.temperature:.1f} °C")
            col6.metric("Water Level", f"{data.water_level:.1f} %")
            col7.metric("Turbidity", f"{data.turbidity:.2f} NTU")
            col8.metric("Timestamp", data.timestamp.strftime("%H:%M:%S"))

            # Status indicators
            for reading in data.readings:
                status_emoji = {"ok": "✅", "warning": "⚠️", "error": "🔴"}.get(reading.status, "❓")
                st.write(f"{status_emoji} {reading.sensor_id}: {reading.value} {reading.unit}")

    with tab2:
        st.header("Leak Detection Analysis")
        col1, col2 = st.columns(2)
        with col1:
            flow_input = st.number_input("Flow Rate (L/min)", value=25.0, key="leak_flow")
            pressure_input = st.number_input("Pressure (bar)", value=4.0, key="leak_pressure")
        with col2:
            ph_input = st.number_input("pH", value=6.5, key="leak_ph")
            ec_input = st.number_input("EC (mS/cm)", value=1.8, key="leak_ec")

        if st.button("🔍 Analyze for Leaks", key="detect_leak"):
            from desert_water_iot.core.leak_detector import LeakDetector
            detector = LeakDetector()
            # Calibrate with simulated baseline
            baseline = [{"flow_rate": 20 + i * 0.5, "pressure": 4.0 + i * 0.1} for i in range(20)]
            detector.calibrate(baseline)
            result = detector.analyze({
                "flow_rate": flow_input,
                "pressure": pressure_input,
                "ph": ph_input,
                "ec": ec_input,
            })

            severity_colors = {"none": "green", "low": "yellow", "medium": "orange", "high": "red", "critical": "darkred"}
            if result.leak_detected:
                st.error(f"🚨 Leak Detected! Severity: **{result.severity.upper()}**")
                st.write(f"Confidence: {result.confidence:.1%}")
                st.write(f"Estimated Loss: {result.estimated_loss_lph:.1f} L/hr")
                st.write(f"Anomaly Score: {result.anomaly_score:.2f}")
            else:
                st.success("✅ No leak detected")
                st.write(f"Anomaly Score: {result.anomaly_score:.2f}")

    with tab3:
        st.header("Hydroponics Optimization")
        crop = st.selectbox("Crop", ["lettuce", "tomato", "cucumber", "basil", "strawberry", "pepper"])
        col1, col2 = st.columns(2)
        with col1:
            hp_ph = st.number_input("Current pH", value=6.2, key="hp_ph")
            hp_ec = st.number_input("Current EC (mS/cm)", value=1.5, key="hp_ec")
        with col2:
            hp_temp = st.number_input("Water Temp (°C)", value=24.0, key="hp_temp")
            hp_level = st.number_input("Water Level (%)", value=75.0, key="hp_level")

        if st.button("🌱 Optimize", key="optimize_hp"):
            from desert_water_iot.core.hydroponics import HydroponicsOptimizer
            optimizer = HydroponicsOptimizer(crop=crop)
            result = optimizer.optimize(
                current_ph=hp_ph,
                current_ec=hp_ec,
                current_temp=hp_temp,
                water_level=hp_level,
            )

            status_colors = {"ok": "success", "warning": "warning", "critical": "error"}
            getattr(st, status_colors.get(result.status, "info"))(f"Status: **{result.status.upper()}**")

            col1, col2, col3 = st.columns(3)
            col1.metric("pH Adjustment", f"{result.ph_adjustment:+.2f}")
            col2.metric("EC Adjustment", f"{result.ec_adjustment:+.2f} mS/cm")
            col3.metric("Irrigation", f"{result.irrigation_minutes} min")

            if result.alerts:
                st.subheader("⚠️ Alerts")
                for alert in result.alerts:
                    st.warning(alert)

            if result.nutrient_dose_ml:
                st.subheader("🧪 Nutrient Dosing (per cycle)")
                for nutrient, dose in result.nutrient_dose_ml.items():
                    st.write(f"  - {nutrient}: {dose:.1f} mL")

    with tab4:
        st.header("Satellite Data")
        data_type = st.selectbox("Data Type", ["NDVI", "Soil Moisture", "Evapotranspiration"])
        date_range = st.selectbox("Date Range", ["7d", "30d", "90d"])

        if st.button("🛰️ Fetch Data", key="fetch_satellite"):
            with st.spinner("Fetching satellite data..."):
                if data_type == "NDVI":
                    from desert_water_iot.satellite import NDVIData
                    ndvi = NDVIData(region=region)
                    data = ndvi.fetch(date_range=date_range)
                    st.metric("Average NDVI", f"{data.mean:.3f}")
                elif data_type == "Soil Moisture":
                    from desert_water_iot.satellite import SoilMoisture
                    sm = SoilMoisture(region=region)
                    data = sm.fetch()
                    st.metric("Average Soil Moisture", f"{data.mean:.4f} m³/m³")
                else:
                    from desert_water_iot.satellite import Evapotranspiration
                    et = Evapotranspiration(region=region)
                    data = et.fetch(days=int(date_range.replace("d", "")))
                    st.metric("Average ET₀", f"{data.mean:.2f} mm/day")

                # Plot
                if data.points:
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=[p.date for p in data.points],
                        y=[p.value for p in data.points],
                        mode='lines+markers',
                        name=data_type,
                    ))
                    fig.update_layout(title=f"{data_type} - {region}", xaxis_title="Date", yaxis_title=data.points[0].unit)
                    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("Built with ❤️ for MENA water security | [GitHub](https://github.com/Wsh7Ash/desert-water-iot) | #Vision2030 #WaterSecurity")


def main():
    create_dashboard()


if __name__ == "__main__":
    main()
