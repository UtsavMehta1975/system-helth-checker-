package system_checks

import (
	"fmt"
	"os/exec"
	"runtime"
	"strings"
)

// GetOSInfo returns the operating system name and version
func GetOSInfo() (string, string, error) {
	osName := runtime.GOOS
	var osVersion string
	var err error

	switch osName {
	case "windows":
		osVersion, err = getWindowsVersion()
	case "darwin":
		osVersion, err = getDarwinVersion()
	case "linux":
		osVersion, err = getLinuxVersion()
	default:
		return osName, "unknown", fmt.Errorf("unsupported operating system: %s", osName)
	}

	if err != nil {
		return osName, "unknown", err
	}

	return osName, osVersion, nil
}

// getWindowsVersion gets Windows version using PowerShell
func getWindowsVersion() (string, error) {
	cmd := exec.Command("powershell", "-Command", "[System.Environment]::OSVersion.VersionString")
	output, err := cmd.Output()
	if err != nil {
		return "unknown", err
	}
	return strings.TrimSpace(string(output)), nil
}

// getDarwinVersion gets macOS version using sw_vers
func getDarwinVersion() (string, error) {
	cmd := exec.Command("sw_vers", "-productVersion")
	output, err := cmd.Output()
	if err != nil {
		return "unknown", err
	}
	return strings.TrimSpace(string(output)), nil
}

// getLinuxVersion gets Linux version from /etc/os-release
func getLinuxVersion() (string, error) {
	cmd := exec.Command("cat", "/etc/os-release")
	output, err := cmd.Output()
	if err != nil {
		return "unknown", err
	}

	lines := strings.Split(string(output), "\n")
	for _, line := range lines {
		if strings.HasPrefix(line, "PRETTY_NAME=") {
			version := strings.Trim(line, "PRETTY_NAME=")
			version = strings.Trim(version, "\"")
			return version, nil
		}
	}

	return "unknown", fmt.Errorf("could not determine Linux version")
}

// executeCommand executes a shell command and returns the output
func executeCommand(name string, args ...string) (string, error) {
	cmd := exec.Command(name, args...)
	output, err := cmd.Output()
	if err != nil {
		return "", err
	}
	return strings.TrimSpace(string(output)), nil
}

// commandExists checks if a command exists in the system PATH
func commandExists(name string) bool {
	_, err := exec.LookPath(name)
	return err == nil
}
