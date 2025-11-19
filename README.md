# AWS Well-Architected Framework Analyzer

This tool analyzes your AWS resources against the 6 pillars of the AWS Well-Architected Framework and generates comprehensive reports in multiple formats.

## 🏗️ Well-Architected Pillars Analyzed

1. **Operational Excellence** - Monitoring, automation, and operational procedures
2. **Security** - Data protection, access controls, and security configurations  
3. **Reliability** - Fault tolerance, backup strategies, and disaster recovery
4. **Performance Efficiency** - Resource optimization and performance monitoring
5. **Cost Optimization** - Cost-effective resource usage and waste elimination
6. **Sustainability** - Environmental impact and resource efficiency

## 🚀 Quick Start

### Single Account Analysis:
1. **Run single account analysis**:
   ```cmd
   run_analysis.bat
   ```

### Multi-Account Analysis (RWC Organization):
1. **Run multi-account analysis**:
   ```cmd
   run_multi_account_analysis.bat
   ```

### Manual Execution:
```cmd
pip install -r requirements.txt
# Single account
python aws_well_architected_analyzer.py
# Multi-account
python multi_account_analyzer.py
```

## 📊 Generated Reports

### Single Account Reports:
- **Excel**: `aws_well_architected_report_YYYYMMDD_HHMMSS.xlsx`
- **PDF**: `aws_well_architected_report_YYYYMMDD_HHMMSS.pdf`
- **PowerPoint**: `aws_well_architected_report_YYYYMMDD_HHMMSS.pptx`

### Multi-Account Reports:
- **Consolidated Excel**: `multi_account_well_architected_report_YYYYMMDD_HHMMSS.xlsx`
  - Organization summary across all pillars
  - Account-by-account summary
  - Individual account detailed findings
  - Cross-account comparison

### Report Features:
- Summary sheets with findings by pillar
- Detailed findings with recommendations
- Professional formatting for sharing
- Ready for executive presentations

## 🔍 Analysis Coverage

### Resources Analyzed:
- EC2 instances and configurations
- EBS volumes and snapshots
- S3 buckets and policies
- RDS instances and backups
- Lambda functions
- Security groups and VPCs
- CloudWatch alarms

### Key Checks:
- Security group configurations
- Encryption settings
- Backup and disaster recovery
- Resource tagging
- Cost optimization opportunities
- Performance efficiency
- Sustainability practices

## 📋 Sample Findings

- Overly permissive security groups
- Unencrypted resources
- Missing backups
- Unattached EBS volumes
- Outdated instance types
- Missing monitoring
- Poor tagging practices

## 🔧 Customization

Modify the script to:
- Add more AWS services
- Customize severity levels
- Add custom checks
- Modify report format

## 🛡️ Security

- Read-only access to AWS resources
- No sensitive data stored
- Local report generation
- Credentials handled securely