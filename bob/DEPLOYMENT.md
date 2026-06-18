# CEMEX Procurement System - IBM Code Engine Deployment Guide

## Prerequisites

1. IBM Cloud account with Code Engine enabled
2. IBM DB2 database instance on IBM Cloud
3. IBM Cloud CLI installed
4. Docker installed (for local testing)

## Database Setup

### 1. Create DB2 Instance on IBM Cloud

```bash
# Login to IBM Cloud
ibmcloud login

# Create DB2 instance (if not already created)
ibmcloud resource service-instance-create cemex-db2 \
  dashdb-for-transactions free us-south

# Get DB2 credentials
ibmcloud resource service-key-create cemex-db2-key Manager \
  --instance-name cemex-db2
```

### 2. Initialize Database Schema

```bash
# Connect to your DB2 instance and run the initialization script
db2 -tvf database/init_db2.sql
```

## Local Docker Testing

### 1. Build Docker Image

```bash
cd cemex-procurement
docker build -t cemex-procurement:latest .
```

### 2. Run Locally

```bash
docker run -p 8080:8080 \
  -e DB2_HOSTNAME=your-db2-hostname \
  -e DB2_PORT=50000 \
  -e DB2_DATABASE=your-database-name \
  -e DB2_USERNAME=your-username \
  -e DB2_PASSWORD=your-password \
  -e DB2_SECURITY=SSL \
  -e FLASK_ENV=production \
  cemex-procurement:latest
```

### 3. Test the Application

```bash
# Health check
curl http://localhost:8080/health

# API root
curl http://localhost:8080/

# Test an endpoint
curl http://localhost:8080/api/locations
```

## IBM Code Engine Deployment

### 1. Setup Code Engine Project

```bash
# Install Code Engine plugin
ibmcloud plugin install code-engine

# Create a Code Engine project
ibmcloud ce project create --name cemex-procurement

# Select the project
ibmcloud ce project select --name cemex-procurement
```

### 2. Create Container Registry

```bash
# Create namespace in IBM Container Registry
ibmcloud cr namespace-add cemex-procurement

# Login to container registry
ibmcloud cr login
```

### 3. Build and Push Image

```bash
# Tag the image
docker tag cemex-procurement:latest \
  us.icr.io/cemex-procurement/cemex-procurement:latest

# Push to IBM Container Registry
docker push us.icr.io/cemex-procurement/cemex-procurement:latest
```

### 4. Create Secrets for DB2 Credentials

```bash
# Create secret for DB2 connection
ibmcloud ce secret create --name db2-credentials \
  --from-literal DB2_HOSTNAME=your-db2-hostname \
  --from-literal DB2_PORT=50000 \
  --from-literal DB2_DATABASE=your-database-name \
  --from-literal DB2_USERNAME=your-username \
  --from-literal DB2_PASSWORD=your-password \
  --from-literal DB2_SECURITY=SSL
```

### 5. Deploy Application

```bash
# Deploy the application
ibmcloud ce application create --name cemex-procurement \
  --image us.icr.io/cemex-procurement/cemex-procurement:latest \
  --registry-secret icr-secret \
  --env-from-secret db2-credentials \
  --env FLASK_ENV=production \
  --port 8080 \
  --min-scale 1 \
  --max-scale 5 \
  --cpu 1 \
  --memory 2G \
  --request-timeout 300

# Get application URL
ibmcloud ce application get --name cemex-procurement
```

### 6. Update Application (for future deployments)

```bash
# Build new image
docker build -t cemex-procurement:latest .

# Tag and push
docker tag cemex-procurement:latest \
  us.icr.io/cemex-procurement/cemex-procurement:v2
docker push us.icr.io/cemex-procurement/cemex-procurement:v2

# Update application
ibmcloud ce application update --name cemex-procurement \
  --image us.icr.io/cemex-procurement/cemex-procurement:v2
```

## Environment Variables

The application requires the following environment variables:

### Required
- `DB2_HOSTNAME` - DB2 database hostname
- `DB2_PORT` - DB2 port (default: 50000)
- `DB2_DATABASE` - Database name
- `DB2_USERNAME` - Database username
- `DB2_PASSWORD` - Database password

### Optional
- `DB2_SECURITY` - Security protocol (default: SSL)
- `FLASK_ENV` - Environment (development/production)
- `PORT` - Application port (default: 8080)
- `CORS_ORIGINS` - Allowed CORS origins (default: *)

## Monitoring and Logs

### View Application Logs

```bash
# View recent logs
ibmcloud ce application logs --name cemex-procurement

# Follow logs in real-time
ibmcloud ce application logs --name cemex-procurement --follow
```

### Monitor Application

```bash
# Get application status
ibmcloud ce application get --name cemex-procurement

# List application instances
ibmcloud ce application list
```

## Scaling

### Manual Scaling

```bash
# Scale up
ibmcloud ce application update --name cemex-procurement \
  --min-scale 2 --max-scale 10

# Scale down
ibmcloud ce application update --name cemex-procurement \
  --min-scale 1 --max-scale 3
```

### Auto-scaling

Code Engine automatically scales based on:
- HTTP requests
- CPU usage
- Memory usage

Configure in the application update command:
```bash
ibmcloud ce application update --name cemex-procurement \
  --concurrency 100 \
  --concurrency-target 80
```

## Troubleshooting

### Application Won't Start

1. Check logs:
   ```bash
   ibmcloud ce application logs --name cemex-procurement
   ```

2. Verify secrets:
   ```bash
   ibmcloud ce secret get --name db2-credentials
   ```

3. Test DB2 connection:
   ```bash
   # From a pod with DB2 client
   db2 connect to DATABASE user USERNAME using PASSWORD
   ```

### Database Connection Issues

1. Verify DB2 credentials
2. Check network connectivity
3. Ensure SSL certificates are valid
4. Verify DB2 instance is running

### Performance Issues

1. Check application metrics in IBM Cloud dashboard
2. Review logs for slow queries
3. Consider increasing CPU/memory allocation
4. Add database indexes if needed

## Security Best Practices

1. **Never commit credentials** - Use secrets management
2. **Use SSL/TLS** - Enable for DB2 connections
3. **Rotate credentials** - Regularly update passwords
4. **Limit CORS origins** - Set specific allowed origins in production
5. **Enable authentication** - Add API authentication layer
6. **Monitor access** - Review logs regularly
7. **Keep dependencies updated** - Regular security updates

## Cost Optimization

1. **Right-size resources** - Start with minimal CPU/memory
2. **Use auto-scaling** - Scale down during low traffic
3. **Monitor usage** - Review IBM Cloud billing dashboard
4. **Optimize queries** - Reduce database load
5. **Cache responses** - Implement caching where appropriate

## Backup and Recovery

### Database Backup

```bash
# Backup DB2 database
db2 backup database DBNAME to /backup/path

# Restore from backup
db2 restore database DBNAME from /backup/path
```

### Application Rollback

```bash
# Rollback to previous version
ibmcloud ce application update --name cemex-procurement \
  --image us.icr.io/cemex-procurement/cemex-procurement:previous-version
```

## Support

For issues or questions:
1. Check application logs
2. Review IBM Code Engine documentation
3. Contact IBM Cloud support
4. Review this deployment guide

## Additional Resources

- [IBM Code Engine Documentation](https://cloud.ibm.com/docs/codeengine)
- [IBM DB2 Documentation](https://www.ibm.com/docs/en/db2)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Docker Documentation](https://docs.docker.com/)