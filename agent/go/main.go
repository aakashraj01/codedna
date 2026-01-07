// CodeDNA Agent - Go Implementation
// High-performance metrics collector and config deployer
// Build: go build -o codedna-agent
// Usage: ./codedna-agent start

package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"io/ioutil"
	"net/http"
	"os"
	"runtime"
	"time"

	"github.com/shirou/gopsutil/v3/cpu"
	"github.com/shirou/gopsutil/v3/mem"
	"github.com/shirou/gopsutil/v3/disk"
	"github.com/shirou/gopsutil/v3/net"
)

const (
	Version = "0.1.0"
	DefaultBackendURL = "http://localhost:8000"
	DefaultInterval = 60
)

type Agent struct {
	APIKey     string
	BackendURL string
	ProjectID  string
	Stack      StackInfo
}

type StackInfo struct {
	Language  string `json:"language"`
	Framework string `json:"framework"`
	Database  string `json:"database"`
	Cache     string `json:"cache"`
}

type Metrics struct {
	Timestamp    string                 `json:"timestamp"`
	CPUUsage     float64                `json:"cpu_usage"`
	MemoryUsage  float64                `json:"memory_usage"`
	DiskUsage    float64                `json:"disk_usage"`
	Network      map[string]interface{} `json:"network,omitempty"`
	AgentVersion string                 `json:"agent_version"`
	Stack        StackInfo              `json:"stack"`
	ProjectID    string                 `json:"project_id"`
}

// DetectStack auto-detects the backend stack
func (a *Agent) DetectStack() StackInfo {
	fmt.Println("🔍 Detecting stack...")
	
	stack := StackInfo{
		Language:  "unknown",
		Framework: "unknown",
		Database:  "unknown",
		Cache:     "unknown",
	}
	
	// Check for Node.js
	if _, err := os.Stat("package.json"); err == nil {
		stack.Language = "node.js"
		
		// Read package.json
		data, _ := ioutil.ReadFile("package.json")
		var pkg map[string]interface{}
		json.Unmarshal(data, &pkg)
		
		deps, ok := pkg["dependencies"].(map[string]interface{})
		if ok {
			if _, exists := deps["express"]; exists {
				stack.Framework = "express"
			} else if _, exists := deps["fastify"]; exists {
				stack.Framework = "fastify"
			}
		}
	}
	
	// Check for Python
	if _, err := os.Stat("requirements.txt"); err == nil {
		stack.Language = "python"
		
		data, _ := ioutil.ReadFile("requirements.txt")
		content := string(data)
		
		if contains(content, "fastapi") {
			stack.Framework = "fastapi"
		} else if contains(content, "flask") {
			stack.Framework = "flask"
		} else if contains(content, "django") {
			stack.Framework = "django"
		}
	}
	
	// Check for Go
	if _, err := os.Stat("go.mod"); err == nil {
		stack.Language = "go"
		
		data, _ := ioutil.ReadFile("go.mod")
		content := string(data)
		
		if contains(content, "gin") {
			stack.Framework = "gin"
		} else if contains(content, "fiber") {
			stack.Framework = "fiber"
		}
	}
	
	// Check for Java
	if _, err := os.Stat("pom.xml"); err == nil {
		stack.Language = "java"
		stack.Framework = "spring-boot"
	}
	
	// Check docker-compose for database/cache
	if _, err := os.Stat("docker-compose.yml"); err == nil {
		data, _ := ioutil.ReadFile("docker-compose.yml")
		content := string(data)
		
		if contains(content, "postgres") {
			stack.Database = "postgresql"
		} else if contains(content, "mysql") {
			stack.Database = "mysql"
		} else if contains(content, "mongodb") {
			stack.Database = "mongodb"
		}
		
		if contains(content, "redis") {
			stack.Cache = "redis"
		}
	}
	
	a.Stack = stack
	
	fmt.Println("✅ Stack detected:")
	fmt.Printf("   • Language: %s\n", stack.Language)
	fmt.Printf("   • Framework: %s\n", stack.Framework)
	fmt.Printf("   • Database: %s\n", stack.Database)
	fmt.Printf("   • Cache: %s\n", stack.Cache)
	
	return stack
}

// CollectMetrics gathers system performance metrics
func (a *Agent) CollectMetrics() (Metrics, error) {
	metrics := Metrics{
		Timestamp:    time.Now().UTC().Format(time.RFC3339),
		AgentVersion: Version,
		Stack:        a.Stack,
		ProjectID:    a.ProjectID,
	}
	
	// CPU usage
	cpuPercent, err := cpu.Percent(time.Second, false)
	if err == nil && len(cpuPercent) > 0 {
		metrics.CPUUsage = cpuPercent[0]
	}
	
	// Memory usage
	vmem, err := mem.VirtualMemory()
	if err == nil {
		metrics.MemoryUsage = vmem.UsedPercent
	}
	
	// Disk usage
	diskStat, err := disk.Usage("/")
	if err == nil {
		metrics.DiskUsage = diskStat.UsedPercent
	}
	
	// Network I/O
	netIO, err := net.IOCounters(false)
	if err == nil && len(netIO) > 0 {
		metrics.Network = map[string]interface{}{
			"bytes_sent":    netIO[0].BytesSent,
			"bytes_recv":    netIO[0].BytesRecv,
			"packets_sent":  netIO[0].PacketsSent,
			"packets_recv":  netIO[0].PacketsRecv,
		}
	}
	
	return metrics, nil
}

// SendMetrics sends collected metrics to CodeDNA backend
func (a *Agent) SendMetrics(metrics Metrics) error {
	data, err := json.Marshal(metrics)
	if err != nil {
		return err
	}
	
	req, err := http.NewRequest("POST", a.BackendURL+"/api/v1/metrics", bytes.NewBuffer(data))
	if err != nil {
		return err
	}
	
	req.Header.Set("Content-Type", "application/json")
	if a.APIKey != "" {
		req.Header.Set("Authorization", "Bearer "+a.APIKey)
	}
	
	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return fmt.Errorf("server returned status %d", resp.StatusCode)
	}
	
	return nil
}

// StartMonitoring starts continuous metric collection
func (a *Agent) StartMonitoring(interval int) {
	fmt.Printf("📊 Starting monitoring (interval: %ds)\n", interval)
	fmt.Println("Press Ctrl+C to stop")
	
	ticker := time.NewTicker(time.Duration(interval) * time.Second)
	defer ticker.Stop()
	
	for {
		select {
		case <-ticker.C:
			metrics, err := a.CollectMetrics()
			if err != nil {
				fmt.Printf("⚠️  Failed to collect metrics: %v\n", err)
				continue
			}
			
			err = a.SendMetrics(metrics)
			if err != nil {
				fmt.Printf("⚠️  Failed to send metrics: %v\n", err)
			} else {
				fmt.Printf("✅ Metrics sent | CPU: %.1f%% | Memory: %.1f%%\n", 
					metrics.CPUUsage, metrics.MemoryUsage)
			}
		}
	}
}

func main() {
	// Define subcommands
	detectCmd := flag.NewFlagSet("detect", flag.ExitOnError)
	startCmd := flag.NewFlagSet("start", flag.ExitOnError)
	
	// Start command flags
	intervalFlag := startCmd.Int("interval", DefaultInterval, "Collection interval in seconds")
	
	if len(os.Args) < 2 {
		fmt.Println("CodeDNA Agent v" + Version)
		fmt.Println("Usage: codedna-agent <command> [options]")
		fmt.Println("\nCommands:")
		fmt.Println("  detect  - Detect backend stack")
		fmt.Println("  start   - Start monitoring")
		os.Exit(1)
	}
	
	// Load environment variables
	apiKey := os.Getenv("CODEDNA_API_KEY")
	backendURL := os.Getenv("CODEDNA_BACKEND_URL")
	if backendURL == "" {
		backendURL = DefaultBackendURL
	}
	projectID := os.Getenv("CODEDNA_PROJECT_ID")
	
	// Create agent
	agent := &Agent{
		APIKey:     apiKey,
		BackendURL: backendURL,
		ProjectID:  projectID,
	}
	
	switch os.Args[1] {
	case "detect":
		detectCmd.Parse(os.Args[2:])
		agent.DetectStack()
	
	case "start":
		startCmd.Parse(os.Args[2:])
		
		if projectID == "" {
			fmt.Println("❌ No project ID found. Set CODEDNA_PROJECT_ID environment variable")
			os.Exit(1)
		}
		
		agent.DetectStack()
		agent.StartMonitoring(*intervalFlag)
	
	default:
		fmt.Printf("Unknown command: %s\n", os.Args[1])
		os.Exit(1)
	}
}

// Helper function
func contains(s, substr string) bool {
	return bytes.Contains([]byte(s), []byte(substr))
}

