# Azure Multi-Cloud Configuration Setup Guide

## Quick Setup
This guide helps you configure the Azure integration for the multi-cloud monitoring system.

### Prerequisites
- Azure subscription with appropriate permissions
- Python environment with required packages installed
- Backend and frontend services configured

### Azure Credentials Setup

#### Option 1: Environment Variables (Recommended for Development)
Create a `.env` file in the backend directory:

```env
# Azure Configuration
AZURE_SUBSCRIPTION_ID=your_subscription_id_here
AZURE_TENANT_ID=your_tenant_id_here
AZURE_CLIENT_ID=your_app_client_id_here
AZURE_CLIENT_SECRET=your_app_secret_here

# Azure Resource Configuration
AZURE_RESOURCE_GROUP=cloud-monitor-rg
AZURE_LOCATION=eastus
AZURE_VM_SIZE=Standard_B1s

# Azure Monitor Configuration
AZURE_WORKSPACE_ID=your_log_analytics_workspace_id
AZURE_APPLICATION_INSIGHTS_KEY=your_app_insights_key

# Azure Cost Management
AZURE_BILLING_ACCOUNT_ID=your_billing_account_id
AZURE_ENROLLMENT_ACCOUNT_ID=your_enrollment_account_id

# Azure Notification Configuration
AZURE_COMMUNICATION_CONNECTION_STRING=your_communication_services_string
AZURE_SERVICE_BUS_CONNECTION_STRING=your_service_bus_string
AZURE_EVENT_GRID_ENDPOINT=your_event_grid_endpoint
AZURE_EVENT_GRID_ACCESS_KEY=your_event_grid_key

# Demo Mode (Set to true for development without Azure credentials)
DEMO_MODE=true
```

#### Option 2: Azure CLI Authentication
```bash
# Install Azure CLI if not already installed
az login
az account set --subscription "your-subscription-id"
```

#### Option 3: Managed Identity (Production)
For production environments, use Azure Managed Identity:
- System-assigned managed identity for Azure VMs
- User-assigned managed identity for containerized deployments

### Azure Service Configuration

#### 1. Create Resource Group
```bash
az group create --name cloud-monitor-rg --location eastus
```

#### 2. Create Log Analytics Workspace
```bash
az monitor log-analytics workspace create \
  --resource-group cloud-monitor-rg \
  --workspace-name cloud-monitor-workspace \
  --location eastus
```

#### 3. Create Application Insights
```bash
az monitor app-insights component create \
  --app cloud-monitor-insights \
  --location eastus \
  --resource-group cloud-monitor-rg \
  --application-type web
```

#### 4. Create Communication Services
```bash
az communication create \
  --name cloud-monitor-communication \
  --location global \
  --resource-group cloud-monitor-rg
```

#### 5. Create Service Bus Namespace
```bash
az servicebus namespace create \
  --name cloud-monitor-servicebus \
  --resource-group cloud-monitor-rg \
  --location eastus \
  --sku Standard
```

### Required Azure Permissions

Your Azure service principal or user account needs these permissions:

#### Compute Resources
- `Virtual Machine Contributor` - Manage VMs
- `Reader` - Read resource information

#### Monitoring
- `Monitoring Reader` - Read monitoring data
- `Log Analytics Reader` - Read log analytics data

#### Cost Management
- `Cost Management Reader` - Read billing and cost data
- `Billing Reader` - Read billing account information

#### Notifications
- `Communication Services Contributor` - Send emails
- `Service Bus Data Owner` - Send Service Bus messages
- `EventGrid Data Sender` - Send Event Grid events

### Testing Your Configuration

1. **Test Azure Connection**:
   ```bash
   cd backend
   python -c "from azure.vm_manager import azure_vm_manager; print(azure_vm_manager.list_vms())"
   ```

2. **Test API Endpoints**:
   ```bash
   # Start the backend service
   cd backend
   python main.py
   
   # Test Azure VM listing
   curl http://localhost:8000/api/azure/vms
   
   # Test multi-cloud dashboard
   curl http://localhost:8000/api/multi-cloud/dashboard
   ```

3. **Test Frontend Integration**:
   ```bash
   # Start the frontend service
   cd frontend
   npm run dev
   
   # Navigate to http://localhost:5173
   # Use the provider switcher to test Azure integration
   ```

### Demo Mode Configuration

For development without Azure credentials, set `DEMO_MODE=true` in your `.env` file. This enables:

- Mock Azure VM data with realistic metrics
- Sample cost and billing information
- Simulated notification delivery
- Fake monitoring data for testing

Demo mode provides realistic data for:
- 3-5 mock Azure VMs with different states
- Cost data with trends and breakdowns
- Performance metrics and alerts
- Notification history and channel status

### Troubleshooting

#### Common Issues

1. **Authentication Errors**:
   - Verify Azure credentials in `.env` file
   - Check Azure CLI login status: `az account show`
   - Ensure service principal has required permissions

2. **Permission Denied**:
   - Review Azure RBAC assignments
   - Check subscription-level permissions
   - Verify resource group access

3. **API Timeout**:
   - Check Azure service availability
   - Verify network connectivity
   - Consider increasing timeout values

4. **Missing Resources**:
   - Ensure resource group exists
   - Verify Log Analytics workspace configuration
   - Check Application Insights setup

### Production Deployment

For production environments:

1. **Use Managed Identity**: Replace service principal authentication with managed identity
2. **Enable HTTPS**: Configure SSL/TLS certificates
3. **Set Up Monitoring**: Configure comprehensive logging and alerting
4. **Secure Secrets**: Use Azure Key Vault for sensitive configuration
5. **Scale Configuration**: Adjust resource sizes and instance counts

### Support

For additional help:
- Check the `logs/` directory for error messages
- Review the API documentation at `/docs` endpoint
- Test individual components using the health check endpoints
- Use demo mode for initial setup and testing