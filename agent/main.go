package main

import (
	"crypto/md5"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"

	"agent/config"
	"agent/system_checks"
)

// HealthReport represents the structure of health data sent to backend
type HealthReport struct {
	MachineID       string    `json:"machine_id"`
	Hostname        string    `json:"hostname"`
	OSName          string    `json:"os_name"`
	OSVersion       string    `json:"os_version"`
	Timestamp       time.Time `json:"timestamp"`
	DiskEncrypted   bool      `json:"disk_encrypted"`
	OSUpdated       bool      `json:"os_updated"`
	AntivirusStatus bool      `json:"antivirus_status"`
	SleepSettings   bool      `json:"sleep_settings"`
	ReportHash      string    `json:"report_hash"`
}

// Agent represents the main monitoring agent
type Agent struct {
	config     *config.Config
	lastHash   string
	httpClient *http.Client
}

// NewAgent creates a new monitoring agent instance
func NewAgent(cfg *config.Config) *Agent {
	return &Agent{
		config: cfg,
		httpClient: &http.Client{
			Timeout: 30 * time.Second,
		},
	}
}

// performHealthChecks executes all system health checks
func (a *Agent) performHealthChecks() (*HealthReport, error) {
	log.Println("Performing system health checks...")

	// Get system information
	hostname, err := os.Hostname()
	if err != nil {
		return nil, fmt.Errorf("failed to get hostname: %w", err)
	}

	osName, osVersion, err := system_checks.GetOSInfo()
	if err != nil {
		return nil, fmt.Errorf("failed to get OS info: %w", err)
	}

	// Perform platform-specific checks
	diskEncrypted, err := system_checks.CheckDiskEncryption()
	if err != nil {
		log.Printf("Warning: Failed to check disk encryption: %v", err)
		diskEncrypted = false
	}

	osUpdated, err := system_checks.CheckOSUpdates()
	if err != nil {
		log.Printf("Warning: Failed to check OS updates: %v", err)
		osUpdated = false
	}

	antivirusStatus, err := system_checks.CheckAntivirus()
	if err != nil {
		log.Printf("Warning: Failed to check antivirus: %v", err)
		antivirusStatus = false
	}

	sleepSettings, err := system_checks.CheckSleepSettings()
	if err != nil {
		log.Printf("Warning: Failed to check sleep settings: %v", err)
		sleepSettings = false
	}

	// Create health report
	report := &HealthReport{
		MachineID:       a.config.MachineID,
		Hostname:        hostname,
		OSName:          osName,
		OSVersion:       osVersion,
		Timestamp:       time.Now(),
		DiskEncrypted:   diskEncrypted,
		OSUpdated:       osUpdated,
		AntivirusStatus: antivirusStatus,
		SleepSettings:   sleepSettings,
	}

	// Generate hash for state change detection
	reportData, err := json.Marshal(report)
	if err != nil {
		return nil, fmt.Errorf("failed to marshal report: %w", err)
	}

	report.ReportHash = fmt.Sprintf("%x", md5.Sum(reportData))

	return report, nil
}

// sendReport sends health report to backend
func (a *Agent) sendReport(report *HealthReport) error {
	reportData, err := json.Marshal(report)
	if err != nil {
		return fmt.Errorf("failed to marshal report for sending: %w", err)
	}

	url := fmt.Sprintf("%s/report", a.config.BackendAPIURL)

	req, err := http.NewRequest("POST", url, strings.NewReader(string(reportData)))
	if err != nil {
		return fmt.Errorf("failed to create request: %w", err)
	}

	req.Header.Set("Content-Type", "application/json")

	resp, err := a.httpClient.Do(req)
	if err != nil {
		return fmt.Errorf("failed to send report: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("backend returned status: %d", resp.StatusCode)
	}

	log.Printf("Successfully sent health report to backend")
	return nil
}

// runMonitoringLoop executes the main monitoring loop
func (a *Agent) runMonitoringLoop() {
	log.Printf("Starting monitoring loop with %d second intervals", a.config.CheckIntervalSeconds)

	ticker := time.NewTicker(time.Duration(a.config.CheckIntervalSeconds) * time.Second)
	defer ticker.Stop()

	// Perform initial check
	if err := a.performAndSendCheck(); err != nil {
		log.Printf("Initial check failed: %v", err)
	}

	// Main monitoring loop
	for {
		select {
		case <-ticker.C:
			if err := a.performAndSendCheck(); err != nil {
				log.Printf("Health check failed: %v", err)
			}
		}
	}
}

// performAndSendCheck performs health checks and sends report if state changed
func (a *Agent) performAndSendCheck() error {
	report, err := a.performHealthChecks()
	if err != nil {
		return fmt.Errorf("failed to perform health checks: %w", err)
	}

	// Check if state has changed
	if report.ReportHash == a.lastHash {
		log.Println("No state change detected, skipping report")
		return nil
	}

	// State has changed, send report
	log.Println("State change detected, sending report to backend")
	if err := a.sendReport(report); err != nil {
		return fmt.Errorf("failed to send report: %w", err)
	}

	// Update last hash
	a.lastHash = report.ReportHash
	return nil
}

// setupSignalHandling configures graceful shutdown
func (a *Agent) setupSignalHandling() {
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)

	go func() {
		sig := <-sigChan
		log.Printf("Received signal %v, shutting down gracefully...", sig)
		os.Exit(0)
	}()
}

func main() {
	log.Println("Starting System Health Monitoring Agent...")

	// Load configuration
	cfg, err := config.LoadConfig()
	if err != nil {
		log.Fatalf("Failed to load configuration: %v", err)
	}

	// Create agent instance
	agent := NewAgent(cfg)

	// Setup graceful shutdown
	agent.setupSignalHandling()

	// Start monitoring loop
	agent.runMonitoringLoop()
}
