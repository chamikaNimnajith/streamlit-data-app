

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Data Visualization Dashboard",
    page_icon="📊",
    layout="wide"
)

# Title and description
st.title("📊 Data Visualization Dashboard")
st.markdown("""
A simple yet powerful tool for exploring and visualizing your data. 
Upload a CSV file and create interactive visualizations in seconds.
""")

# Sidebar for file upload
st.sidebar.header("1. Upload Your Data")
uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type="csv")

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None

if uploaded_file is not None:
    try:
        # Read the CSV file
        df = pd.read_csv(uploaded_file)
        st.session_state.df = df
        
        st.sidebar.success("✅ File uploaded successfully!")

        # Detect date columns
        date_columns = []
        for col in df.columns:
            try:
                if pd.to_datetime(df[col], errors='coerce').notna().all():
                    date_columns.append(col)
            except:
                pass

        # Define column types
        numerical_columns = df.select_dtypes(include=np.number).columns.tolist()
        categorical_columns = df.select_dtypes(include=['object']).columns.tolist()
        all_columns = df.columns.tolist()
        x_y_axis_columns = list(set(numerical_columns + date_columns))

        # Display basic info
        st.header("📋 Data Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Rows", df.shape[0])
        with col2:
            st.metric("Columns", df.shape[1])
        with col3:
            st.metric("Numerical Columns", len(numerical_columns))
        with col4:
            st.metric("Categorical Columns", len(categorical_columns))
        
        # Show data preview
        with st.expander("View Data Preview"):
            st.dataframe(df.head(10))
            
            st.write("**Column Information:**")
            col_info = pd.DataFrame({
                'Column': df.columns,
                'Data Type': df.dtypes,
                'Missing Values': df.isnull().sum(),
                'Unique Values': [df[col].nunique() for col in df.columns]
            })
            st.dataframe(col_info)
        
        # Visualization section
        st.header("📈 Create Visualizations")
        
        # Chart type selection
        chart_type = st.selectbox(
            "Select Chart Type",
            ["Scatter Plot", "Line Chart", "Bar Chart", "Histogram", "Box Plot", "Pie Chart"]
        )

        # Chart configuration based on type
        if chart_type == "Scatter Plot":
            col1, col2, col3 = st.columns(3)
            with col1:
                x_axis = st.selectbox("X-axis", x_y_axis_columns)
            with col2:
                y_axis = st.selectbox("Y-axis", x_y_axis_columns)
            with col3:
                color_by = st.selectbox("Color by", ["None"] + categorical_columns)
            
            if st.button("Generate Scatter Plot"):
                fig = px.scatter(df, x=x_axis, y=y_axis, color=color_by if color_by != "None" else None,
                               title=f"{y_axis} vs {x_axis}", hover_data=all_columns)
                st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "Line Chart":
            col1, col2, col3 = st.columns(3)
            with col1:
                x_axis = st.selectbox("X-axis", x_y_axis_columns)
            with col2:
                y_axis = st.selectbox("Y-axis", x_y_axis_columns)
            with col3:
                color_by = st.selectbox("Color by", ["None"] + categorical_columns)
            
            if st.button("Generate Line Chart"):
                fig = px.line(df, x=x_axis, y=y_axis, color=color_by if color_by != "None" else None,
                            title=f"{y_axis} over {x_axis}")
                st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "Bar Chart":
            col1, col2, col3 = st.columns(3)
            with col1:
                x_axis = st.selectbox("X-axis", categorical_columns + date_columns)
            with col2:
                y_axis = st.selectbox("Y-axis", x_y_axis_columns)
            with col3:
                color_by = st.selectbox("Color by", ["None"] + categorical_columns)
            
            if st.button("Generate Bar Chart"):
                if color_by != "None":
                    bar_data = df.groupby([x_axis, color_by])[y_axis].mean().reset_index()
                    fig = px.bar(bar_data, x=x_axis, y=y_axis, color=color_by,
                               title=f"Average {y_axis} by {x_axis}")
                else:
                    bar_data = df.groupby(x_axis)[y_axis].mean().reset_index()
                    fig = px.bar(bar_data, x=x_axis, y=y_axis,
                               title=f"Average {y_axis} by {x_axis}")
                st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "Histogram":
            col1, col2 = st.columns(2)
            with col1:
                column = st.selectbox("Select Column", x_y_axis_columns)
            with col2:
                color_by = st.selectbox("Color by", ["None"] + categorical_columns)
            
            if st.button("Generate Histogram"):
                fig = px.histogram(df, x=column, color=color_by if color_by != "None" else None,
                                 title=f"Distribution of {column}", nbins=30)
                st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "Box Plot":
            col1, col2 = st.columns(2)
            with col1:
                numerical_col = st.selectbox("Numerical Column", x_y_axis_columns)
            with col2:
                categorical_col = st.selectbox("Categorical Column", categorical_columns + date_columns)
            
            if st.button("Generate Box Plot"):
                fig = px.box(df, x=categorical_col, y=numerical_col,
                           title=f"Distribution of {numerical_col} by {categorical_col}")
                st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "Pie Chart":
            column = st.selectbox("Select Column", categorical_columns)
            if st.button("Generate Pie Chart"):
                value_counts = df[column].value_counts().reset_index()
                value_counts.columns = [column, 'count']
                fig = px.pie(value_counts, names=column, values='count',
                           title=f"Distribution of {column}")
                st.plotly_chart(fig, use_container_width=True)
        
        # Quick Statistics Section
        st.header("🔢 Quick Statistics")
        
        if numerical_columns:
            selected_stat_col = st.selectbox("Select column for statistics", numerical_columns)
            
            if selected_stat_col:
                stats = df[selected_stat_col].describe()
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Mean", f"{stats['mean']:.2f}")
                with col2:
                    st.metric("Median", f"{df[selected_stat_col].median():.2f}")
                with col3:
                    st.metric("Standard Deviation", f"{stats['std']:.2f}")
                with col4:
                    st.metric("Missing Values", f"{df[selected_stat_col].isnull().sum()}")
        
        # Data Filtering
        st.header("🔍 Filter Data")
        
        if categorical_columns:
            filter_column = st.selectbox("Filter by column", ["None"] + categorical_columns)
            
            if filter_column != "None":
                unique_values = df[filter_column].unique().tolist()
                selected_values = st.multiselect(
                    f"Select {filter_column} values",
                    unique_values,
                    default=unique_values[:min(3, len(unique_values))]
                )
                
                if selected_values:
                    filtered_df = df[df[filter_column].isin(selected_values)]
                    st.write(f"**Filtered Data:** {len(filtered_df)} rows")
                    st.dataframe(filtered_df.head(10))
        
        # Export Section
        # st.header("💾 Export")
        
        # col1, col2 = st.columns(2)
        # with col1:
        #     if st.button("Download Processed Data as CSV"):
        #         csv = df.to_csv(index=False)
        #         st.download_button(
        #             label="Download CSV",
        #             data=csv,
        #             file_name="processed_data.csv",
        #             mime="text/csv"
        #         )
        
        # with col2:
        #     if st.button("Generate Data Report"):
        #         st.write("**Data Summary Report**")
        #         st.write(f"- Total records: {df.shape[0]}")
        #         st.write(f"- Total features: {df.shape[1]}")
        #         st.write(f"- Numerical columns: {len(numerical_columns)}")
        #         st.write(f"- Categorical columns: {len(categorical_columns)}")
        #         st.write(f"- Missing values: {df.isnull().sum().sum()}")
    
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        st.info("Please make sure you've uploaded a valid CSV file.")

else:
    # Demo section when no file is uploaded
    st.header("Welcome! 👋")
    
    st.markdown("""
    ### How to use this dashboard:
    
    1. **Upload your data** using the sidebar on the left
    2. **Explore your data** with the overview section
    3. **Create visualizations** using various chart types
    4. **Analyze statistics** with quick metrics
    5. **Filter and export** your data as needed
    
    ### Supported Features:
    - 📈 Multiple chart types (Scatter, Line, Bar, Histogram, Box, Pie)
    - 🔢 Statistical analysis and summary statistics
    - 🔍 Data filtering and exploration
    - 💾 Data export capabilities
    - 📱 Responsive and interactive visualizations
    
    ### Perfect for:
    - Exploratory Data Analysis (EDA)
    - Data quality assessment
    - Quick data visualization
    - Sharing insights with stakeholders
    """)
    
    # Show sample with built-in dataset
    if st.button("Load Sample Dataset for Demo"):
        @st.cache_data
        def load_sample_data():
            return px.data.iris()
        
        sample_df = load_sample_data()
        st.session_state.df = sample_df
        st.rerun()

# Footer
st.markdown("---")
st.markdown("Built with Streamlit • Perfect for Data Science Projects")
