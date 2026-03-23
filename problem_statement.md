## Problem Statement
A Zoning & Land Use Data Tool

## Background
Across Canada, a critical piece of the housing affordability puzzle remains hidden in fragmented, somewhat inaccessible data: local land use policies and zoning regulations. While we know that restrictive zoning can drive up housing costs, limits density, and perpetuates exclusionary development patterns, there's no comprehensive way to analyze these policies at scale.

Each municipality maintains its own zoning bylaws, official plans, and land use regulations—often buried in PDFs, spread across multiple websites, or locked in formats that resist analysis. Researchers, policymakers, developers, and housing advocates need this data to understand how municipal policies affect housing supply, but accessing it requires manually visiting thousands of municipal websites and parsing tens of thousands of documents.

## Task
Design and build a web-scraping tool and data platform that aggregates local land use policies and zoning regulations into a searchable, analyzable, open national dataset.

## Features

- **Scrape and ingest municipal zoning data** from local government websites, starting with one province but designed to scale nationally. This includes:
  - Zoning bylaws
  - Official plans
  - Permitted use tables
  - Density regulations
  - Parking requirements
  - Setback rules

- **Parse and structure the data** into a standardized format that allows for comparison across jurisdictions. Extract key metrics such as:
  - Minimum lot sizes
  - Building heights
  - Dwelling unit restrictions
  - Parking mandates
  - Permitted housing types

- **Create a searchable database and API** that allows users to query zoning regulations by:
  - Municipality
  - Policy type
  - Housing restriction
  - Geographic area  
  The data should be accessible to researchers, journalists, developers, and advocacy organizations.

- **Visualize the data** to show patterns and outliers, including:
  - Where are the most restrictive zoning policies?
  - Which municipalities allow multi-family housing?
  - Where do parking requirements add the most cost?  
  Build maps, dashboards, or comparison tools that make the findings accessible.

- **Automate updates and validation** to keep the dataset current as municipalities update their bylaws. Include mechanisms to:
  - Flag changes
  - Verify data accuracy
  - Handle variations in how municipalities structure their regulations