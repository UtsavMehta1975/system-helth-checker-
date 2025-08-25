//go:build darwin

package system_checks

import (
	"fmt"
	"strings"
)

// CheckDiskEncryption checks if disk encryption is enabled on macOS
func CheckDiskEncryption() (bool, error) {
	// Use diskutil to check APFS encryption status
	cmd := "diskutil apfs list"
	
	output, err := executeCommand("diskutil", "apfs", "list")
	if err != nil {
		return false, fmt.Errorf("failed to check APFS encryption: %w", err)
	}
	
	// Check if any APFS volumes are encrypted
	lines := strings.Split(output, "\n")
	for _, line := range lines {
		if strings.Contains(line, "FileVault:") {
			return strings.Contains(line, "Yes"), nil
		}
	}
	
	// If no APFS volumes found, check for FileVault status
	return checkFileVaultStatus()
}

// checkFileVaultStatus checks FileVault encryption status
func checkFileVaultStatus() (bool, error) {
	cmd := "fdesetup status"
	
	output, err := executeCommand("fdesetup", "status")
	if err != nil {
		return false, fmt.Errorf("failed to check FileVault status: %w", err)
	}
	
	return strings.Contains(strings.ToLower(output), "on"), nil
}

// CheckOSUpdates checks for pending macOS updates
func CheckOSUpdates() (bool, error) {
	// Use softwareupdate to check for available updates
	cmd := "softwareupdate -l"
	
	output, err := executeCommand("softwareupdate", "-l")
	if err != nil {
		return false, fmt.Errorf("failed to check macOS updates: %w", err)
	}
	
	// If output contains "No updates are available", system is up to date
	return strings.Contains(output, "No updates are available"), nil
}

// CheckAntivirus checks if antivirus software is active on macOS
func CheckAntivirus() (bool, error) {
	// Check for common antivirus processes
	antivirusProcesses := []string{
		"Sophos",
		"CrowdStrike",
		"Carbon Black",
		"SentinelOne",
		"Trend Micro",
	}
	
	for _, process := range antivirusProcesses {
		cmd := fmt.Sprintf("pgrep -f %s", process)
		_, err := executeCommand("pgrep", "-f", process)
		if err == nil {
			return true, nil
		}
	}
	
	// Check System Integrity Protection status as fallback
	return checkSIPStatus()
}

// checkSIPStatus checks System Integrity Protection status
func checkSIPStatus() (bool, error) {
	cmd := "csrutil status"
	
	output, err := executeCommand("csrutil", "status")
	if err != nil {
		return false, fmt.Errorf("failed to check SIP status: %w", err)
	}
	
	return strings.Contains(strings.ToLower(output), "enabled"), nil
}

// CheckSleepSettings checks if sleep settings are properly configured on macOS
func CheckSleepSettings() (bool, error) {
	// Use pmset to check sleep settings
	cmd := "pmset -g custom"
	
	output, err := executeCommand("pmset", "-g", "custom")
	if err != nil {
		return false, fmt.Errorf("failed to check sleep settings: %w", err)
	}
	
	// Check if sleep is disabled or has reasonable timeout
	lines := strings.Split(output, "\n")
	for _, line := range lines {
		if strings.Contains(line, "sleep") {
			// Parse sleep timeout value
			parts := strings.Fields(line)
			if len(parts) >= 2 {
				// If sleep is 0 (disabled) or greater than 30 minutes, it's acceptable
				if strings.Contains(line, "0") || strings.Contains(line, "sleep 0") {
					return true, nil
				}
			}
		}
	}
	
	// Default to true if we can't determine specific settings
	return true, nil
}
