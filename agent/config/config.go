package config

import (
	"fmt"
	"io/ioutil"
	"os"
	"path/filepath"

	"github.com/google/uuid"
	"gopkg.in/yaml.v2"
)

// Config represents the agent configuration
type Config struct {
	BackendAPIURL       string `yaml:"backend_api_url"`
	MachineID           string `yaml:"machine_id"`
	CheckIntervalSeconds int    `yaml:"check_interval_seconds"`
}

// LoadConfig loads configuration from file or creates default
func LoadConfig() (*Config, error) {
	configPath := "config.yaml"
	
	// Check if config file exists
	if _, err := os.Stat(configPath); os.IsNotExist(err) {
		// Create default configuration
		config := &Config{
			BackendAPIURL:       "http://localhost:8000/api/v1",
			MachineID:           generateMachineID(),
			CheckIntervalSeconds: 1800, // 30 minutes
		}
		
		if err := SaveConfig(config, configPath); err != nil {
			return nil, fmt.Errorf("failed to create default config: %w", err)
		}
		
		return config, nil
	}
	
	// Load existing configuration
	data, err := ioutil.ReadFile(configPath)
	if err != nil {
		return nil, fmt.Errorf("failed to read config file: %w", err)
	}
	
	var config Config
	if err := yaml.Unmarshal(data, &config); err != nil {
		return nil, fmt.Errorf("failed to parse config file: %w", err)
	}
	
	// Validate configuration
	if err := validateConfig(&config); err != nil {
		return nil, fmt.Errorf("invalid configuration: %w", err)
	}
	
	// Generate machine ID if not present
	if config.MachineID == "" {
		config.MachineID = generateMachineID()
		if err := SaveConfig(&config, configPath); err != nil {
			return nil, fmt.Errorf("failed to save config with machine ID: %w", err)
		}
	}
	
	return &config, nil
}

// SaveConfig saves configuration to file
func SaveConfig(config *Config, path string) error {
	data, err := yaml.Marshal(config)
	if err != nil {
		return fmt.Errorf("failed to marshal config: %w", err)
	}
	
	if err := ioutil.WriteFile(path, data, 0644); err != nil {
		return fmt.Errorf("failed to write config file: %w", err)
	}
	
	return nil
}

// generateMachineID creates a unique machine identifier
func generateMachineID() string {
	return uuid.New().String()
}

// validateConfig validates configuration values
func validateConfig(config *Config) error {
	if config.BackendAPIURL == "" {
		return fmt.Errorf("backend_api_url is required")
	}
	
	if config.CheckIntervalSeconds <= 0 {
		return fmt.Errorf("check_interval_seconds must be positive")
	}
	
	if config.CheckIntervalSeconds < 60 {
		return fmt.Errorf("check_interval_seconds must be at least 60 seconds")
	}
	
	return nil
}

// GetConfigPath returns the path to the configuration file
func GetConfigPath() string {
	// Try to find config in current directory first
	if _, err := os.Stat("config.yaml"); err == nil {
		return "config.yaml"
	}
	
	// Try to find config in executable directory
	exe, err := os.Executable()
	if err == nil {
		exeDir := filepath.Dir(exe)
		configPath := filepath.Join(exeDir, "config.yaml")
		if _, err := os.Stat(configPath); err == nil {
			return configPath
		}
	}
	
	// Default to current directory
	return "config.yaml"
}
