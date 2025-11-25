# AsFam Automation System

A comprehensive Python automation system for automating data entry into the AsFam website using Selenium WebDriver.

## Features

- **Configuration Management**: Store website URL and user credentials securely
- **Excel Processing**: Automatically process Excel files with patient data
- **Multi-User Support**: Handle different tariff categories (A, B, C) with separate user accounts
- **Automated Data Entry**: Automatically enter daily patient data into the AsFam system
- **Error Handling**: Comprehensive logging and error recovery
- **User-Friendly Interface**: Easy-to-use menu system

## Project Structure

```
AsFamBot/
├── main.py                 # Main launcher script
├── config_manager.py       # Configuration management
├── excel_processor.py      # Excel file processing
├── asfam_automation.py     # Selenium automation logic
├── requirements.txt        # Python dependencies
├── asfam_config.json      # Configuration file (auto-generated)
├── asfam_automation.log   # Log file (auto-generated)
└── README.md              # This file
```

## Prerequisites

- Python 3.8 or higher
- Google Chrome browser
- Stable internet connection

## Installation

1. **Clone or download the project files**

2. **Set up the virtual environment** (recommended):

   ```bash
   python3 -m venv asfam_venv
   source asfam_venv/bin/activate  # On Windows: asfam_venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Quick Start

1. **Run the main application**:

   ```bash
   python main.py
   ```

2. **Configure settings** (first time only):

   - Select option 1 from the main menu
   - Enter the website URL (e.g., https://asfam.verua.ch)
   - Enter credentials for Tariff A user
   - Enter credentials for Tariffs B/C user

3. **Run automation**:
   - Select option 3 from the main menu
   - Provide the path to your Excel file when prompted
   - The system will automatically process all patients

### Step-by-Step Guide

#### 1. Configuration Setup

Run the configuration setup to store your website URL and user credentials:

```bash
python config_manager.py
```

Or use the main menu:

```bash
python main.py
# Then select option 1
```

#### 2. Excel File Preparation

Your Excel file should follow this structure:

- File naming: `Export_AsFam AG_YYYY_MM.xlsx` (e.g., `Export_AsFam AG_2025_09.xlsx`)
- Sheet name: "Verrechenbare Posten Export"
- Required columns: Klient, Pat.-Nr, geb., Tarif, Total, Einheit
- Date columns: Columns with dates in format YYYY-MM-DD

#### 3. Testing Excel Processing

Test your Excel file without running automation:

```bash
python main.py
# Then select option 2
```

#### 4. Running Automation

When ready, run the full automation:

```bash
python main.py
# Then select option 3
```

## Excel File Format

The system expects Excel files with the following structure:

| Klient       | Pat.-Nr | geb.       | Tarif | Total | Einheit | 2025-09-01 | 2025-09-02 | ... |
| ------------ | ------- | ---------- | ----- | ----- | ------- | ---------- | ---------- | --- |
| Patient Name | 1234567 | 1990-01-01 | a     | 100   | Min     | 50         | 50         | ... |

**Important Notes:**

- Tariff values: 'a', 'b', or 'c'
- Tariff A uses user_creds_a credentials
- Tariffs B and C use user_creds_bc credentials
- Empty cells or zeros are ignored
- Multiple entries for the same patient are handled automatically

## Configuration

The system stores configuration in `asfam_config.json`:

```json
{
  "website_url": "https://asfam.verua.ch",
  "user_creds_a": {
    "username": "user_a",
    "password": "password_a"
  },
  "user_creds_bc": {
    "username": "user_bc",
    "password": "password_bc"
  },
  "is_configured": true
}
```

## Troubleshooting

### Common Issues

1. **WebDriver Issues**:

   - Ensure Chrome is installed and updated
   - Check internet connection
   - Verify the website URL is accessible

2. **Excel File Issues**:

   - Verify file follows the expected format
   - Check that the sheet name is correct
   - Ensure date columns are properly formatted

3. **Login Issues**:
   - Verify credentials are correct
   - Check if the website structure has changed
   - Review the log file for detailed error messages

### Log Files

- **asfam_automation.log**: Detailed automation logs
- Check this file for troubleshooting automation issues

### Manual Testing

You can test individual components:

```bash
# Test configuration
python config_manager.py

# Test Excel processing
python excel_processor.py

# Test automation (requires configuration)
python asfam_automation.py
```

## Security Notes

- Credentials are stored locally in `asfam_config.json`
- The file is not encrypted - keep it secure
- Consider using environment variables for production use

## Development

### Adding New Features

1. **Modify automation logic**: Edit `asfam_automation.py`
2. **Change Excel processing**: Edit `excel_processor.py`
3. **Update configuration**: Edit `config_manager.py`

### Website Structure Changes

If the AsFam website structure changes, update the XPath selectors in `asfam_automation.py`:

- Login form selectors
- Patient search selectors
- Data entry field selectors
- Button selectors

## Support

For issues or questions:

1. Check the log file: `asfam_automation.log`
2. Verify configuration: `asfam_config.json`
3. Ensure Excel file format is correct

## License

This project is for internal use with the AsFam system.
