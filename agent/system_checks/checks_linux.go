//go:build linux

package system_checks

import (
	"fmt"
	"os"
	"strings"
)

// CheckDiskEncryption checks if disk encryption is enabled on Linux
func CheckDiskEncryption() (bool, error) {
	// Check for LUKS encrypted devices using cryptsetup
	if commandExists("cryptsetup") {
		output, err := executeCommand("cryptsetup", "status")
		if err == nil && strings.Contains(output, "LUKS") {
			return true, nil
		}
	}
	
	// Check for dm-crypt devices
	if _, err := os.Stat("/dev/mapper"); err == nil {
		output, err := executeCommand("ls", "/dev/mapper")
		if err == nil && len(strings.TrimSpace(output)) > 0 {
			return true, nil
		}
	}
	
	// Check if root filesystem is encrypted
	return checkRootEncryption()
}

// checkRootEncryption checks if the root filesystem is encrypted
func checkRootEncryption() (bool, error) {
	// Check /proc/cmdline for cryptdevice parameter
	output, err := executeCommand("cat", "/proc/cmdline")
	if err != nil {
		return false, fmt.Errorf("failed to read kernel command line: %w", err)
	}
	
	return strings.Contains(output, "cryptdevice"), nil
}

// CheckOSUpdates checks for pending Linux updates
func CheckOSUpdates() (bool, error) {
	// Try different package managers
	if commandExists("apt") {
		return checkAptUpdates()
	} else if commandExists("yum") {
		return checkYumUpdates()
	} else if commandExists("dnf") {
		return checkDnfUpdates()
	} else if commandExists("pacman") {
		return checkPacmanUpdates()
	}
	
	return false, fmt.Errorf("no supported package manager found")
}

// checkAptUpdates checks for Debian/Ubuntu updates
func checkAptUpdates() (bool, error) {
	// Update package list
	_, err := executeCommand("apt", "update")
	if err != nil {
		return false, fmt.Errorf("failed to update package list: %w", err)
	}
	
	// Check for available upgrades
	output, err := executeCommand("apt", "list", "--upgradable")
	if err != nil {
		return false, fmt.Errorf("failed to check for upgrades: %w", err)
	}
	
	// If output contains packages, updates are available
	lines := strings.Split(output, "\n")
	upgradeCount := 0
	for _, line := range lines {
		if strings.Contains(line, "/") && !strings.Contains(line, "WARNING") {
			upgradeCount++
		}
	}
	
	return upgradeCount == 0, nil
}

// checkYumUpdates checks for Red Hat/CentOS updates
func checkYumUpdates() (bool, error) {
	output, err := executeCommand("yum", "check-update", "--quiet")
	if err != nil {
		// Exit code 100 means updates are available
		if strings.Contains(err.Error(), "exit status 100") {
			return false, nil
		}
		return false, fmt.Errorf("failed to check yum updates: %w", err)
	}
	
	return true, nil
}

// checkDnfUpdates checks for Fedora updates
func checkDnfUpdates() (bool, error) {
	output, err := executeCommand("dnf", "check-update", "--quiet")
	if err != nil {
		// Exit code 100 means updates are available
		if strings.Contains(err.Error(), "exit status 100") {
			return false, nil
		}
		return false, fmt.Errorf("failed to check dnf updates: %w", err)
	}
	
	return true, nil
}

// checkPacmanUpdates checks for Arch Linux updates
func checkPacmanUpdates() (bool, error) {
	output, err := executeCommand("pacman", "-Qu")
	if err != nil {
		return false, fmt.Errorf("failed to check pacman updates: %w", err)
	}
	
	return len(strings.TrimSpace(output)) == 0, nil
}

// CheckAntivirus checks if antivirus software is active on Linux
func CheckAntivirus() (bool, error) {
	// Check for common Linux antivirus processes
	antivirusProcesses := []string{
		"clamav",
		"clamd",
		"freshclam",
		"rkhunter",
		"chkrootkit",
		"tripwire",
		"aide",
	}
	
	for _, process := range antivirusProcesses {
		_, err := executeCommand("pgrep", process)
		if err == nil {
			return true, nil
		}
	}
	
	// Check if SELinux is enabled as security measure
	return checkSELinuxStatus()
}

// checkSELinuxStatus checks if SELinux is enabled
func checkSELinuxStatus() (bool, error) {
	output, err := executeCommand("getenforce")
	if err != nil {
		return false, fmt.Errorf("failed to check SELinux status: %w", err)
	}
	
	return strings.Contains(strings.ToLower(output), "enforcing"), nil
}

// CheckSleepSettings checks if sleep settings are properly configured on Linux
func CheckSleepSettings() (bool, error) {
	// Check systemd sleep target status
	if commandExists("systemctl") {
		output, err := executeCommand("systemctl", "status", "sleep.target")
		if err == nil {
			// If sleep target is masked or disabled, it's secure
			if strings.Contains(output, "masked") || strings.Contains(output, "disabled") {
				return true, nil
			}
		}
	}
	
	// Check /etc/systemd/sleep.conf
	if _, err := os.Stat("/etc/systemd/sleep.conf"); err == nil {
		output, err := executeCommand("cat", "/etc/systemd/sleep.conf")
		if err == nil && strings.Contains(output, "AllowSuspend=no") {
			return true, nil
		}
	}
	
	// Default to true if we can't determine specific settings
	return true, nil
}
