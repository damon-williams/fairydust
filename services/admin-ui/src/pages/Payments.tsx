import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { AdminAPI } from '../lib/admin-api';
import { toast } from 'sonner';

interface PaymentTransaction {
  id: string;
  user_id: string;
  fairyname: string;
  dust_amount: number;
  transaction_status: string;
  description: string;
  payment_id?: string;
  receipt_verification_status?: string;
  apple_transaction_id?: string;
  apple_product_id?: string;
  payment_amount_cents?: number;
  created_at: string;
  metadata?: any;
}

interface PaymentStats {
  total_transactions: number;
  total_revenue_cents: number;
  successful_purchases: number;
  failed_verifications: number;
  apple_transactions: number;
}

export default function Payments() {
  const [transactions, setTransactions] = useState<PaymentTransaction[]>([]);
  const [stats, setStats] = useState<PaymentStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [searchUserId, setSearchUserId] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');

  useEffect(() => {
    fetchPaymentData();
  }, [filterStatus, searchUserId]);

  const fetchPaymentData = async () => {
    try {
      setLoading(true);
      
      // Fetch payment transactions
      const params = new URLSearchParams();
      if (searchUserId) params.append('user_id', searchUserId);
      if (filterStatus !== 'all') params.append('status', filterStatus);
      
      const transactionsResponse = await AdminAPI.get(`/payments/transactions?${params}`);
      setTransactions(transactionsResponse.transactions || []);
      
      // Fetch payment stats
      const statsResponse = await AdminAPI.get('/payments/stats');
      setStats(statsResponse);
      
    } catch (error) {
      console.error('Error fetching payment data:', error);
      toast.error('Failed to fetch payment data');
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string, verificationStatus?: string) => {
    if (status === 'completed' && verificationStatus === 'verified') {
      return <Badge variant="default" className="bg-green-600">Verified</Badge>;
    } else if (status === 'completed' && !verificationStatus) {
      return <Badge variant="secondary">Completed</Badge>;
    } else if (verificationStatus === 'failed') {
      return <Badge variant="destructive">Failed Verification</Badge>;
    } else if (status === 'pending') {
      return <Badge variant="outline">Pending</Badge>;
    } else {
      return <Badge variant="outline">{status}</Badge>;
    }
  };

  const formatCurrency = (cents?: number) => {
    if (!cents) return 'N/A';
    return `$${(cents / 100).toFixed(2)}`;
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Payment Management</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i}>
              <CardHeader className="animate-pulse">
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                <div className="h-8 bg-gray-200 rounded w-1/2"></div>
              </CardHeader>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Payment Management</h1>
        <Button onClick={fetchPaymentData} variant="outline">
          Refresh Data
        </Button>
      </div>

      {/* Stats Cards */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Transactions</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.total_transactions}</div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Revenue</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{formatCurrency(stats.total_revenue_cents)}</div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Successful Purchases</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-green-600">{stats.successful_purchases}</div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Failed Verifications</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-red-600">{stats.failed_verifications}</div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Filters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium mb-2 block">User ID</label>
              <Input
                placeholder="Search by user ID..."
                value={searchUserId}
                onChange={(e) => setSearchUserId(e.target.value)}
              />
            </div>
            
            <div>
              <label className="text-sm font-medium mb-2 block">Status</label>
              <Select value={filterStatus} onValueChange={setFilterStatus}>
                <SelectTrigger>
                  <SelectValue placeholder="All statuses" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Statuses</SelectItem>
                  <SelectItem value="verified">✅ Verified (Apple confirmed)</SelectItem>
                  <SelectItem value="completed">Completed (Transaction done)</SelectItem>
                  <SelectItem value="pending">Pending (In progress)</SelectItem>
                  <SelectItem value="failed">Failed</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Transactions Table */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Transactions</CardTitle>
          <CardDescription>
            Payment transactions with receipt verification status
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>User</TableHead>
                <TableHead>Product</TableHead>
                <TableHead>DUST Earned</TableHead>
                <TableHead>Price (USD)</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Apple Transaction</TableHead>
                <TableHead>Date</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {transactions.map((transaction) => (
                <TableRow key={transaction.id}>
                  <TableCell>
                    <div>
                      <div className="font-medium">{transaction.fairyname}</div>
                      <div className="text-xs text-gray-500 font-mono">{transaction.user_id.substring(0, 8)}...</div>
                    </div>
                  </TableCell>
                  <TableCell>
                    <div>
                      <div className="font-medium">{transaction.apple_product_id || 'N/A'}</div>
                      <div className="text-xs text-gray-500">{transaction.description || ''}</div>
                    </div>
                  </TableCell>
                  <TableCell>{transaction.dust_amount} DUST</TableCell>
                  <TableCell className="font-semibold">{formatCurrency(transaction.payment_amount_cents)}</TableCell>
                  <TableCell>
                    {getStatusBadge(transaction.transaction_status, transaction.receipt_verification_status)}
                  </TableCell>
                  <TableCell className="font-mono text-xs">
                    {transaction.apple_transaction_id ? 
                      `${transaction.apple_transaction_id.substring(0, 12)}...` : 
                      'N/A'
                    }
                  </TableCell>
                  <TableCell className="text-xs">
                    {formatDate(transaction.created_at)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
          
          {transactions.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No payment transactions found
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}