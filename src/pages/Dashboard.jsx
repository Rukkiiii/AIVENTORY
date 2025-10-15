//Dashboard.jsx - Connected to Inventory and AI Predictions
import React, { useState, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import Box from '@mui/material/Box';
import Drawer from '@mui/material/Drawer';
import List from '@mui/material/List';
import ListItem from '@mui/material/ListItem';
import ListItemButton from '@mui/material/ListItemButton';
import ListItemIcon from '@mui/material/ListItemIcon';
import ListItemText from '@mui/material/ListItemText';
import Divider from '@mui/material/Divider';
import Typography from '@mui/material/Typography';
import LogoutIcon from '@mui/icons-material/Logout';
import DashboardIcon from '@mui/icons-material/Dashboard';
import InventoryIcon from '@mui/icons-material/Inventory';
import PeopleIcon from '@mui/icons-material/People';
import QrCodeScannerIcon from '@mui/icons-material/QrCodeScanner';
import AssessmentIcon from '@mui/icons-material/Assessment';
import SettingsIcon from '@mui/icons-material/Settings';
import StorageIcon from '@mui/icons-material/Storage';
import WarningIcon from '@mui/icons-material/Warning';
import ErrorIcon from '@mui/icons-material/Error';
import RefreshIcon from '@mui/icons-material/Refresh';
import Avatar from '@mui/material/Avatar';
import Chip from '@mui/material/Chip';
import Alert from '@mui/material/Alert';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area
} from 'recharts';
import Paper from '@mui/material/Paper';
import Grid from '@mui/material/Grid';
import Button from '@mui/material/Button';
import Stack from '@mui/material/Stack';
import IconButton from '@mui/material/IconButton';

const drawerWidth = 250;

const navLinks = [
  { to: '/dashboard', icon: <DashboardIcon />, text: 'Dashboard' },
  { to: '/inventory', icon: <InventoryIcon />, text: 'Inventory' },
  { to: '/suppliers', icon: <PeopleIcon />, text: 'Suppliers' },
  { to: '/scan', icon: <QrCodeScannerIcon />, text: 'Barcode Scan' },
  { to: '/reports', icon: <AssessmentIcon />, text: 'Reports' },
  { to: '/settings', icon: <SettingsIcon />, text: 'Settings' },
];

const Dashboard = () => {
  const location = useLocation();
  const navigate = useNavigate();
  
  // State for inventory and AI predictions
  const [inventory, setInventory] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [dashboardStats, setDashboardStats] = useState({
    totalItems: 0,
    lowStockAlerts: 0,
    criticalItems: 0,
    urgentItems: 0
  });
  const [error, setError] = useState(null);
  const [lastRefresh, setLastRefresh] = useState(new Date());

  // Your actual motorcycle parts inventory
  const motorcycleParts = [
    { id: 1, name: 'Brake Pads', sku: 'BRK-PAD-004', category: 'Brakes', stock: 15, threshold: 20, status: 'Active' },
    { id: 2, name: 'Motorcycle Battery', sku: 'BAT-YTX-001', category: 'Battery', stock: 45, threshold: 50, status: 'Active' },
    { id: 3, name: 'Engine Oil (10W-40)', sku: 'OIL-10W40-002', category: 'Lubricants', stock: 32, threshold: 30, status: 'Active' },
    { id: 4, name: 'Drive Chain', sku: 'CHN-520-003', category: 'Transmission', stock: 120, threshold: 50, status: 'Active' },
    { id: 5, name: 'Spark Plug (NGK)', sku: 'SPK-NGK-005', category: 'Electrical', stock: 65, threshold: 40, status: 'Active' },
    { id: 6, name: 'Motor Chain', sku: 'MCH-006', category: 'Transmission', stock: 34, threshold: 12, status: 'Active' },
    { id: 7, name: 'Air Filter', sku: 'FLT-001', category: 'Engine', stock: 25, threshold: 15, status: 'Active' },
    { id: 8, name: 'LED Headlight Bulb', sku: 'MC-ELC-004', category: 'Electrical', stock: 55, threshold: 30, status: 'Active' }
  ];

  // Generate AI predictions based on inventory
  const generatePredictions = () => {
    return motorcycleParts.map(part => {
      const depletionDays = Math.max(1, Math.floor(part.stock / 3));
      const status = part.stock <= part.threshold ? 'critical' : 
                    part.stock <= part.threshold * 1.5 ? 'warning' : 'normal';
      
      return {
        product_id: part.sku,
        product_name: part.name,
        current_stock: part.stock,
        threshold: part.threshold,
        status: status,
        depletion_prediction: {
          depletion_days: depletionDays,
          confidence: 85 + Math.random() * 10
        },
        reorder_suggestion: {
          suggested_quantity: Math.max(20, part.threshold * 2)
        }
      };
    });
  };

  // Generate predictions from real inventory data
  const generatePredictionsFromInventory = (inventoryData) => {
    return inventoryData.map(part => {
      const depletionDays = Math.max(1, Math.floor(part.stock / 3));
      const status = part.stock <= part.threshold ? 'critical' : 
                    part.stock <= part.threshold * 1.5 ? 'warning' : 'normal';
      
      return {
        product_id: part.sku,
        product_name: part.name,
        current_stock: part.stock,
        threshold: part.threshold,
        status: status,
        depletion_prediction: {
          depletion_days: depletionDays,
          confidence: 85 + Math.random() * 10
        },
        reorder_suggestion: {
          suggested_quantity: Math.max(20, part.threshold * 2)
        }
      };
    });
  };

  // Calculate dashboard statistics
  const calculateDashboardStats = () => {
    const currentInventory = inventory.length > 0 ? inventory : motorcycleParts;
    const totalItems = currentInventory.length;
    const lowStockAlerts = currentInventory.filter(part => part.stock <= part.threshold).length;
    const criticalItems = predictions.filter(p => p.status === 'critical').length;
    const urgentItems = predictions.filter(p => p.status === 'urgent').length;
    
    setDashboardStats({
      totalItems,
      lowStockAlerts,
      criticalItems,
      urgentItems
    });
    
    console.log(`📊 Dashboard Stats: Total Items: ${totalItems}, Low Stock: ${lowStockAlerts}, Critical: ${criticalItems}`);
  };

  // Fetch real inventory data from database
  const fetchInventoryData = async () => {
    try {
      setError(null);
      console.log('🔄 Fetching inventory data from database...');
      
      // Fetch real inventory data from database
      const response = await fetch('http://localhost:5001/api/products');
      const inventoryData = await response.json();
      
      if (Array.isArray(inventoryData)) {
        const formattedInventory = inventoryData.map(p => ({
          id: p.Product_id,
          name: p.Product_name,
          sku: p.Product_sku,
          category: p.Product_category,
          stock: p.Product_stock,
          threshold: p.reorder_level,
          status: p.Product_status || 'Active'
        }));
        
        setInventory(formattedInventory);
        console.log(`✅ Fetched ${formattedInventory.length} products from database`);
        
        // Try to fetch AI predictions from ML service
        try {
          const mlResponse = await fetch('http://127.0.0.1:5001/api/predictions?limit=10');
          const mlResult = await mlResponse.json();
          
          if (mlResult.success && mlResult.data) {
            setPredictions(mlResult.data);
          } else {
            // Generate predictions based on real inventory data
            setPredictions(generatePredictionsFromInventory(formattedInventory));
          }
        } catch (mlErr) {
          console.warn('ML service not available, generating predictions from inventory:', mlErr.message);
          setPredictions(generatePredictionsFromInventory(formattedInventory));
        }
        
        calculateDashboardStats();
        setLastRefresh(new Date());
        
      } else {
        throw new Error('Invalid data format received from database');
      }
      
    } catch (err) {
      console.error('❌ Error fetching inventory data:', err);
      setError('Error loading inventory data from database');
      
      // Fallback to local data
      setInventory(motorcycleParts);
      setPredictions(generatePredictions());
      calculateDashboardStats();
      setLastRefresh(new Date());
    }
  };

  // Load data on component mount
  useEffect(() => {
    // Initialize with local data first for immediate display
    setInventory(motorcycleParts);
    setPredictions(generatePredictions());
    calculateDashboardStats();
    
    // Then fetch real data from database
    fetchInventoryData();
  }, []);

  // Recalculate stats when inventory or predictions change
  useEffect(() => {
    calculateDashboardStats();
  }, [inventory, predictions]);

  // Chart data for stock trends
  const chartData = [
    { month: 'Jan', stock: 120, demand: 50 },
    { month: 'Feb', stock: 110, demand: 50 },
    { month: 'Mar', stock: 95, demand: 50 },
    { month: 'Apr', stock: 83, demand: 50 },
    { month: 'May', stock: 70, demand: 45 },
    { month: 'Jun', stock: 60, demand: 30 },
    { month: 'Jul', stock: 20, demand: 20 },
  ];

  return (
    <Box sx={{ display: 'flex' }}>
      {/* Sidebar Drawer */}
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          [`& .MuiDrawer-paper`]: {
            width: drawerWidth,
            boxSizing: 'border-box',
            background: '#fff',
            boxShadow: 'none',
          },
        }}
      >
        <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
          <Box sx={{ p: 3, textAlign: 'center', borderBottom: '1px solid #eee' }}>
            <img src="/assets/logo.jpg" alt="AIVENTORY Logo" className="logo" style={{ width: 60, marginBottom: 8 }} />
            <Typography variant="h6" sx={{ color: '#2E3A8C', fontWeight: 700 }}>AIVENTORY</Typography>
          </Box>
          <List sx={{ flex: 1 }}>
          {navLinks.map(link => (
              <ListItem key={link.to} disablePadding>
                <ListItemButton
                  component={Link}
              to={link.to}
                  selected={location.pathname === link.to}
                >
                  <ListItemIcon sx={{ minWidth: 36 }}>
                    {link.icon}
                  </ListItemIcon>
                  <ListItemText primary={typeof link.text === 'string' ? link.text : String(link.text)} />
                </ListItemButton>
              </ListItem>
            ))}
          </List>
          <Divider />
          <List>
            <ListItem disablePadding>
              <ListItemButton component={Link} to="/">
                <ListItemIcon sx={{ minWidth: 36 }}><LogoutIcon color="error" /></ListItemIcon>
                <ListItemText primary="Log Out" />
              </ListItemButton>
            </ListItem>
          </List>
          <Box sx={{ p: 2, borderTop: '1px solid #eee', display: 'flex', alignItems: 'center', gap: 2 }}>
            <Avatar src="/assets/icons/arthur.jpg" alt="User" sx={{ width: 40, height: 40 }} />
            <Box>
              <Typography className="username" sx={{ fontWeight: 500, fontSize: 15 }}>Admin User</Typography>
              <Typography className="user-role" sx={{ fontSize: 13, color: '#6C757D' }}>Administrator</Typography>
            </Box>
          </Box>
        </Box>
      </Drawer>
      
      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          bgcolor: '#f5f5f7',
          minHeight: '100vh',
          px: 4,
          pt: 4,
          pb: 4,
          display: 'block',
        }}
      >
        <Box
          sx={{
            width: '100%',
            boxSizing: 'border-box',
          }}
        >
          {/* Header */}
          <Box display="flex" justifyContent="space-between" alignItems="center" sx={{ mb: 4, mt: 1 }}>
            <Typography variant="h4" fontWeight={700} sx={{ color: '#2E3A8C' }}>
              Dashboard
            </Typography>
            <Box display="flex" alignItems="center" gap={2}>
              {error && (
                <Alert severity="warning" sx={{ fontSize: '0.75rem', py: 0.5 }}>
                  {error}
                </Alert>
              )}
              <IconButton 
                onClick={fetchInventoryData} 
                sx={{ color: '#2E3A8C' }}
                title="Refresh Inventory Data"
              >
                <RefreshIcon />
              </IconButton>
            </Box>
          </Box>

          {/* Summary Cards */}
          <Grid container spacing={3} justifyContent="center" sx={{ mb: 4 }}>
            <Grid>
              <Paper elevation={3} sx={{
                width: 220,
                p: 1.5,
                borderRadius: 3,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 1,
                bgcolor: '#fff',
                minHeight: 100,
                boxShadow: '0 2px 12px rgba(44,62,80,0.08)',
              }}>
                <Avatar sx={{ bgcolor: '#2E3A8C', width: 32, height: 32, mb: 0.5 }}>
                  <StorageIcon sx={{ fontSize: 18, color: '#fff' }} />
                </Avatar>
                <Typography fontWeight={700} variant="body1" sx={{ mb: 0.25, color: '#2E3A8C' }}>Total Items</Typography>
                <Typography variant="h5" fontWeight={900} sx={{ color: '#FFD166', mb: 0.25 }}>{dashboardStats.totalItems}</Typography>
                <Typography color="text.secondary" fontSize={11}>Motorcycle parts inventory</Typography>
              </Paper>
            </Grid>
            <Grid>
              <Paper elevation={3} sx={{
                width: 220,
                p: 1.5,
                borderRadius: 3,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 1,
                bgcolor: '#fff',
                minHeight: 100,
                boxShadow: '0 2px 12px rgba(44,62,80,0.08)',
              }}>
                <Avatar sx={{ bgcolor: '#FFD166', width: 32, height: 32, mb: 0.5 }}>
                  <WarningIcon sx={{ fontSize: 18, color: '#b48a00' }} />
                </Avatar>
                <Typography fontWeight={700} variant="body1" sx={{ mb: 0.25, color: '#b48a00' }}>Low-Stock Alerts</Typography>
                <Typography variant="h5" fontWeight={900} sx={{ color: '#FFD166', mb: 0.25 }}>{dashboardStats.lowStockAlerts}</Typography>
                <Typography color="text.secondary" fontSize={11}>Item below threshold</Typography>
              </Paper>
            </Grid>
            <Grid>
              <Paper elevation={3} sx={{
                width: 220,
                p: 1.5,
                borderRadius: 3,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 1,
                bgcolor: '#fff',
                minHeight: 100,
                boxShadow: '0 2px 12px rgba(44,62,80,0.08)',
              }}>
                <Avatar sx={{ bgcolor: '#FF6B6B', width: 32, height: 32, mb: 0.5 }}>
                  <ErrorIcon sx={{ fontSize: 18, color: '#fff' }} />
                </Avatar>
                <Typography fontWeight={700} variant="body1" sx={{ mb: 0.25, color: '#FF6B6B' }}>Critical Items</Typography>
                <Typography variant="h5" fontWeight={900} sx={{ color: '#FF6B6B', mb: 0.25 }}>{dashboardStats.criticalItems}</Typography>
                <Typography color="text.secondary" fontSize={11}>Urgent reorder needed</Typography>
              </Paper>
            </Grid>
          </Grid>

          {/* AI-Powered Alerts */}
          <Typography variant="h6" fontWeight={700} sx={{ mb: 2, color: '#2E3A8C' }}>
            AI-Powered Alerts ({predictions.filter(p => p.status === 'critical' || p.status === 'urgent' || p.status === 'warning').length})
          </Typography>
          <Stack spacing={3} sx={{ mb: 4 }}>
            {predictions
              .filter(prediction => prediction.status === 'critical' || prediction.status === 'urgent' || prediction.status === 'warning')
              .slice(0, 3) // Show top 3 alerts
              .map((prediction, index) => {
                const isCritical = prediction.status === 'critical';
                const isUrgent = prediction.status === 'urgent';
                const isWarning = prediction.status === 'warning';
                
                const alertColor = isCritical ? '#FF6B6B' : isUrgent ? '#FF6B6B' : '#FFD166';
                const alertBgColor = isCritical ? '#fbe9e7' : isUrgent ? '#fbe9e7' : '#fff3cd';
                const IconComponent = isCritical || isUrgent ? ErrorIcon : WarningIcon;
                
                return (
                  <Paper key={prediction.product_id} elevation={2} sx={{ p: 3, borderRadius: 3, display: 'flex', alignItems: 'center', gap: 3, flexWrap: { xs: 'wrap', sm: 'nowrap' } }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mr: 2 }}>
                      <Avatar sx={{ bgcolor: alertColor, width: 56, height: 56 }}>
                        <IconComponent sx={{ fontSize: 32 }} />
                      </Avatar>
                    </Box>
                    <Box sx={{ flex: 1, minWidth: 0 }}>
                      <Typography variant="subtitle2" fontWeight={700} sx={{ color: '#2E3A8C', fontSize: 18, mb: 0.25, lineHeight: 1.2 }}>
                        {prediction.product_name}
                      </Typography>
                      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                        <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 500 }}>
                          {prediction.product_id}
                        </Typography>
                        <Chip
                          label={`${Math.round(prediction.depletion_prediction.confidence)}% confidence`}
                          size="small"
                          sx={{ bgcolor: alertBgColor, color: alertColor, fontWeight: 700, fontSize: 11, borderRadius: 2, height: 22 }}
                        />
                      </Box>
                      <Typography color={isCritical || isUrgent ? "error.main" : "warning.main"} fontWeight={700} sx={{ fontSize: 15, mb: 0.5 }}>
                        {isCritical || isUrgent 
                          ? `Predicted to run out in ${prediction.depletion_prediction.depletion_days} days`
                          : `Low stock warning - ${prediction.depletion_prediction.depletion_days} days remaining`
                        }
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                        Stock: <b>{prediction.current_stock}</b> &nbsp;|&nbsp; Threshold: <b>{prediction.threshold}</b>
                      </Typography>
                      <Divider sx={{ my: 1 }} />
                    </Box>
                    <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1} sx={{ minWidth: 180, mt: { xs: 2, sm: 0 } }}>
                      <Button 
                        variant="contained" 
                        color={isCritical || isUrgent ? "error" : "warning"} 
                        sx={{ fontWeight: 700, px: 2 }}
                        onClick={() => navigate('/inventory')}
                      >
                        REORDER NOW
                      </Button>
                      <Button 
                        variant="outlined" 
                        component={Link} 
                        to={`/prediction/${prediction.product_id}`} 
                        sx={{ fontWeight: 700, px: 2 }}
                      >
                        VIEW DETAILS
                      </Button>
                    </Stack>
                  </Paper>
                );
              })}
            
            {predictions.filter(p => p.status === 'critical' || p.status === 'urgent' || p.status === 'warning').length === 0 && (
              <Paper elevation={2} sx={{ p: 3, borderRadius: 3, textAlign: 'center' }}>
                <Typography variant="h6" color="success.main" sx={{ mb: 1 }}>
                  ✅ All Good!
                </Typography>
                <Typography color="text.secondary">
                  No critical alerts. All motorcycle parts are well-stocked.
                </Typography>
              </Paper>
            )}
          </Stack>

          {/* Demand Forecast Chart */}
          <Typography variant="h6" fontWeight={700} sx={{ mb: 2, color: '#2E3A8C' }}>
            Demand Forecast
          </Typography>
          <div className="chart-section">
            <div className="chart-container" style={{ width: '100%', height: 350 }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis label={{ value: 'Stock Level', angle: -90, position: 'insideLeft' }} />
                  <Tooltip />
                  <Legend />
                  <Area type="monotone" dataKey="stock" stroke="#2E3A8C" fill="#2E3A8C" fillOpacity={0.08} />
                  <Line type="monotone" dataKey="stock" stroke="#2E3A8C" strokeWidth={3} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="demand" stroke="#00B4D8" strokeWidth={3} dot={{ r: 4 }} strokeDasharray="5 5" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Box>
      </Box>
    </Box>
  );
};

export default Dashboard;