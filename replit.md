# Overview

This project is a Streamlit-based data analysis application designed to classify database columns into facts and dimensions for data warehousing purposes. The application provides an automated classification system that helps users understand their data structure by identifying which columns represent factual measurements versus dimensional attributes. It includes data visualization capabilities and uses advanced pattern recognition to analyze column characteristics.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit web framework for rapid data app development
- **Layout**: Wide layout configuration for better data visualization
- **User Interface**: Single-page application with interactive components for file upload and data analysis

## Data Processing Architecture
- **Core Library**: Pandas for data manipulation and analysis
- **Classification Logic**: Rule-based system using multiple heuristics:
  - Column name pattern matching with regex
  - Data type analysis (numeric, datetime, boolean)
  - Cardinality analysis (unique value ratios)
  - Statistical measures for fact vs dimension identification
- **Pattern Recognition**: Regular expressions for identifying ID columns and fact-like measurements

## Visualization Components
- **Primary Library**: Matplotlib for basic plotting capabilities
- **Enhanced Styling**: Seaborn for improved statistical visualizations
- **Integration**: Direct embedding within Streamlit interface

## Data Analysis Features
- **Automatic Classification**: Intelligent categorization of columns as facts or dimensions
- **Statistical Analysis**: Calculation of uniqueness percentages and cardinality metrics
- **Pattern Matching**: Advanced regex patterns for common database naming conventions
- **Data Type Detection**: Comprehensive type checking including datetime and boolean recognition

# External Dependencies

## Python Libraries
- **streamlit**: Web application framework for data science applications
- **pandas**: Data manipulation and analysis library
- **matplotlib**: Plotting library for creating static visualizations
- **seaborn**: Statistical data visualization library built on matplotlib
- **re**: Built-in regular expression library for pattern matching

## Data Sources
- **File Upload**: Supports user-uploaded datasets (likely CSV, Excel, or similar formats)
- **Local Processing**: All data processing happens client-side within the Streamlit application

Note: The application appears to be designed for standalone operation without external databases or APIs, focusing on analyzing uploaded datasets for dimensional modeling purposes.