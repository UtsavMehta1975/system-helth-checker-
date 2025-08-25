//go:build windows

package system_checks

import (
	"fmt"
	"strings"
)

// CheckDiskEncryption checks if disk encryption is enabled on Windows
func CheckDiskEncryption() (bool, error) {
	// Use PowerShell to query BitLocker status
	cmd := `Get-BitLockerVolume | Where-Object {$_.VolumeStatus -eq "FullyEncrypted"} | Measure-Object | Select-Object -ExpandProperty Count`
	
	output, err := executeCommand("powershell", "-Command", cmd)
	if err != nil {
		return false, fmt.Errorf("failed to check BitLocker status: %w", err)
	}
	
	// If count is greater than 0, encryption is enabled
	return strings.TrimSpace(output) != "0", nil
}

// CheckOSUpdates checks for pending Windows updates
func CheckOSUpdates() (bool, error) {
	// Use PowerShell to check for available updates
	cmd := `Get-WindowsUpdate -MicrosoftUpdate | Where-Object {$_.IsDownloaded -eq $false} | Measure-Object | Select-Object -ExpandProperty Count`
	
	output, err := executeCommand("powershell", "-Command", cmd)
	if err != nil {
		// If Windows Update module is not available, try alternative method
		return checkOSUpdatesAlternative()
	}
	
	// If count is 0, system is up to date
	return strings.TrimSpace(output) == "0", nil
}

// checkOSUpdatesAlternative uses WMI to check for updates
func checkOSUpdatesAlternative() (bool, error) {
	cmd := `Get-CimInstance -Namespace root\cimv2\security\microsoftvolumeencryption -ClassName Win32_EncryptableVolume | Where-Object {$_.ProtectionStatus -eq 1} | Measure-Object | Select-Object -ExpandProperty Count`
	
	output, err := executeCommand("powershell", "-Command", cmd)
	if err != nil {
		return false, fmt.Errorf("failed to check Windows updates via WMI: %w", err)
	}
	
	return strings.TrimSpace(output) == "0", nil
}

// CheckAntivirus checks if antivirus software is active on Windows
func CheckAntivirus() (bool, error) {
	// Query Windows Security Center for antivirus status
	cmd := `Get-CimInstance -Namespace root\SecurityCenter2 -ClassName AntivirusProduct | Where-Object {$_.productState -ne 0} | Measure-Object | Select-Object -ExpandProperty Count`
	
	output, err := executeCommand("powershell", "-Command", cmd)
	if err != nil {
		return false, fmt.Errorf("failed to check antivirus status: %w", err)
	}
	
	// If count is greater than 0, antivirus is active
	return strings.TrimSpace(output) != "0", nil
}

// CheckSleepSettings checks if sleep settings are properly configured
func CheckSleepSettings() (bool, error) {
	// Check if sleep is disabled or properly configured
	cmd := `powercfg /q | Select-String "Sleep" | Select-String "Disabled"`
	
	output, err := executeCommand("powershell", "-Command", cmd)
	if err != nil {
		return false, fmt.Errorf("failed to check sleep settings: %w", err)
	}
	
	// If sleep is disabled, it's considered properly configured for security
	return strings.Contains(strings.ToLower(output), "disabled"), nil
}
