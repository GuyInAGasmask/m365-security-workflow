#requires -Version 5.1
[CmdletBinding(SupportsShouldProcess=$true)]
param(
    [Parameter(Mandatory=$true)][string]$ConfigFile,
    [Parameter(Mandatory=$true)][string]$OutputDirectory,
    [Parameter(Mandatory=$true)][string]$AuthorizationReference,
    [switch]$AuthorizedTenant,
    [switch]$CertificateAuthentication
)
$ErrorActionPreference = 'Stop'
if (-not $AuthorizedTenant -or [string]::IsNullOrWhiteSpace($AuthorizationReference)) {
    throw 'Written tenant authorization and an explicit AuthorizedTenant switch are required.'
}
if ($PSVersionTable.PSEdition -ne 'Desktop') { throw 'ScubaGear 1.8.0 requires Windows PowerShell 5.1.' }
if (-not (Test-Path -LiteralPath $ConfigFile -PathType Leaf)) { throw 'Reviewed ScubaGear YAML required.' }
# Operator installs/pins dependencies separately; this wrapper never changes permissions.
Import-Module ScubaGear -RequiredVersion 1.8.0 -ErrorAction Stop
$params = @{
    ConfigFilePath = $ConfigFile
    ProductNames = @('aad','exo','teams','sharepoint')
    OutPath = $OutputDirectory
    Quiet = $true
}
if ($CertificateAuthentication) {
    foreach ($name in @('M365_APP_ID','M365_CERTIFICATE_THUMBPRINT','M365_ORGANIZATION')) {
        if ([string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($name))) { throw "Missing variable name: $name" }
    }
    $params.AppID = $env:M365_APP_ID
    $params.CertificateThumbprint = $env:M365_CERTIFICATE_THUMBPRINT
    $params.Organization = $env:M365_ORGANIZATION
}
# Without KeepIndividualJSON, the combined JSON is retained by ScubaGear.
# Review YAML product scope, omissions, cloud and organization before execution.
if ($PSCmdlet.ShouldProcess('Explicitly authorized tenant', 'Read configuration with pinned CISA ScubaGear')) {
    Invoke-SCuBA @params
}
# A successful process exit does not establish control compliance or collection completeness.
# Fill the environment profile from the actual JSON and collection errors, then import.
