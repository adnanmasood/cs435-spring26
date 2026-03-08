# Hyperscaler Counterpart: AWS IAM & Column-Level Security

In a production healthcare system, the equivalent native AWS solution would combine **AWS IAM** with **Amazon Redshift Column-Level Access Control** (or AWS Lake Formation fine-grained access control).

## How it maps to our implementation:

- **RBAC Policy dict**: Maps to IAM Policies / Lake Formation permissions.
- **`load_view(role)`**: Maps to Redshift column-level GRANT or Lake Formation column filters.
- **Data Minimization**: Handled with Lake Formation data filters or S3 Object Lambda.
- **Access Log**: AWS CloudTrail + Amazon CloudWatch Logs automatically track this.

AWS Lake Formation allows data engineers to define column-level and row-level filters on S3 data lakes. When an analyst queries the data through Athena or Glue, Lake Formation enforces that only permitted columns are returned — without any application-level code change needed. CloudTrail automatically logs every data access with timestamp, IAM principal, action, and result, matching exactly our access log.

## Relevant docs:
- [Lake Formation column filtering](https://docs.aws.amazon.com/lake-formation/latest/dg/column-level-filtering.html)
- [Redshift column security](https://docs.aws.amazon.com/redshift/latest/dg/r_GRANT-examples.html)
- [CloudTrail for audit logging](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
